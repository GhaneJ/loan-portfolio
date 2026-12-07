"""Verify repeatability and account history using an isolated test database."""
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor

from run_pipeline import ROOT, environment, pipeline, build

RELATIONS = {
    'raw': ['loan_account', 'loan_balance', 'loan_transaction'],
    'cleansed': ['stg_loan_account', 'stg_loan_balance', 'stg_loan_transaction'],
    'snapshots': ['loan_account_snapshot'],
    'analytics': ['dim_loan_account', 'dim_loan_account_identity', 'dim_date',
                  'fct_loan_balance', 'fct_loan_transaction'],
}


def connect(env, database):
    return psycopg2.connect(host=env.get('PGHOST', 'localhost'),
                            port=env.get('PGPORT', '5432'),
                            user=env.get('PGUSER', 'postgres'),
                            password=env['PGPASSWORD'], dbname=database)


def fingerprint(env):
    conn = connect(env, env['LOAN_PORTFOLIO_DATABASE'])
    try:
        with conn.cursor() as cur:
            result = {}
            for schema, tables in RELATIONS.items():
                for table in tables:
                    cur.execute(sql.SQL('select row_to_json(t)::text from {} as t').format(sql.Identifier(schema, table)))
                    rows = sorted(row[0] for row in cur.fetchall())
                    content = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
                    result[f'{schema}.{table}'] = {'rows': len(rows), 'sha256': hashlib.sha256(content.encode('utf-8')).hexdigest()}
            return result
    finally:
        conn.close()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def change_account(env):
    conn = connect(env, env['LOAN_PORTFOLIO_DATABASE'])
    try:
        with conn, conn.cursor() as cur:
            cur.execute('''select "LoanAccountId", "CurrentInvoiceFee" from raw.loan_account
                           where "CurrentInvoiceFee" not in ('NULL', '')
                           order by "LoanAccountId"::bigint limit 1''')
            account, original = cur.fetchone()
            old = Decimal(original.replace(',', '.'))
            new = old + Decimal('1')
            cur.execute('''update raw.loan_account set "CurrentInvoiceFee" = %s
                           where "LoanAccountId" = %s''', (format(new, 'f').replace('.', ','), account))
            require(cur.rowcount == 1, 'Expected exactly one changed account.')
        return int(account), old, new
    finally:
        conn.close()


def versions(env, account):
    conn = connect(env, env['LOAN_PORTFOLIO_DATABASE'])
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute('''select loan_account_key, current_invoice_fee, valid_from, valid_to, is_current
                           from analytics.dim_loan_account where loan_account_id = %s
                           order by valid_from''', (account,))
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def main():
    env = environment()
    database = 'loan_portfolio_verify_' + uuid4().hex[:12]
    env['LOAN_PORTFOLIO_DATABASE'] = database
    admin = connect(env, 'postgres')
    admin.autocommit = True
    created = False
    try:
        with admin.cursor() as cur:
            cur.execute(sql.SQL('create database {}').format(sql.Identifier(database)))
        created = True
        print(f'Isolated verification database: {database}', flush=True)
        pipeline(env)
        first = fingerprint(env)
        pipeline(env)
        second = fingerprint(env)
        require(first == second, 'Repeated full pipeline changed one or more relations.')
        print('PASS: all 12 relations have identical row counts and content hashes.', flush=True)
        account, old, new = change_account(env)
        initial = versions(env, account)
        require(len(initial) == 1 and initial[0]['is_current'] and initial[0]['current_invoice_fee'] == old,
                'Unexpected initial account version.')
        # The test change is in the isolated raw table; do not reload the original CSV here.
        build(env)
        history = versions(env, account)
        require(len(history) == 2, 'Expected exactly two versions.')
        previous, current = history
        require(previous['loan_account_key'] == initial[0]['loan_account_key'] and
                previous['valid_from'] == initial[0]['valid_from'] and
                previous['current_invoice_fee'] == old and not previous['is_current'] and
                previous['valid_to'] == current['valid_from'] and
                current['current_invoice_fee'] == new and current['is_current'] and
                current['valid_to'] is None and current['loan_account_key'] != previous['loan_account_key'],
                'Account history is inconsistent.')
        changed = fingerprint(env)
        for name in ('snapshots.loan_account_snapshot', 'analytics.dim_loan_account'):
            require(changed[name]['rows'] == first[name]['rows'] + 1, f'Unexpected history count: {name}')
        for name in ('analytics.fct_loan_balance', 'analytics.fct_loan_transaction', 'analytics.dim_date'):
            require(changed[name] == first[name], f'Account change unexpectedly altered {name}')
        build(env)
        require(changed == fingerprint(env), 'Repeated build after the change altered output.')
        print('PASS: old version retained; new version current; unchanged rerun creates no extra version.', flush=True)
        print(f'Test account: {account}; invoice fee: {old} -> {new}', flush=True)
        report = {'verified_at_utc': datetime.now(timezone.utc).isoformat(),
                  'database': database, 'baseline': first, 'repeat': second,
                  'changed': changed, 'account_id': account, 'versions': history,
                  'result': 'PASS'}
    finally:
        try:
            if created:
                with admin.cursor() as cur:
                    cur.execute(sql.SQL('drop database {}').format(sql.Identifier(database)))
                print('Isolated verification database removed.', flush=True)
        finally:
            admin.close()
    output = ROOT / 'verification' / 'pipeline_verification.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2, default=str), encoding='utf-8')
    print(f'Verification evidence: {output}')


if __name__ == '__main__':
    main()
