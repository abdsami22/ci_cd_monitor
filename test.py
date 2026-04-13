from src.github_collector import get_workflow_runs

try:
    runs = get_workflow_runs(days=7)
    print('✓ Connected to GitHub')
    print(f'✓ Found {len(runs)} workflow runs')

    if runs:
        print(f'✓ Latest run: {runs[0]["name"]} - {runs[0]["conclusion"]}')

except Exception as e:
    print(f'✗ Error: {e}')