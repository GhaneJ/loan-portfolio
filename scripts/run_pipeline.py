"""Run the raw ingestion and dbt build in dependency order."""
import getpass
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def environment():
    env = os.environ.copy()
    if not env.get('PGPASSWORD'):
        env['PGPASSWORD'] = getpass.getpass('PostgreSQL password: ')
    env['DBT_ENGINE_MANAGE_STATE'] = '0'
    env['LOAN_PORTFOLIO_DATABASE'] = 'loan_portfolio'
    return env


def run(command, env):
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def build(env):
    executable = Path(sys.executable).with_name('dbt.exe' if os.name == 'nt' else 'dbt')
    run([str(executable), 'build', '--profiles-dir', 'config'], env)


def pipeline(env):
    run([sys.executable, 'scripts/load_raw.py'], env)
    build(env)


if __name__ == '__main__':
    try:
        pipeline(environment())
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    print('Pipeline completed successfully.')
