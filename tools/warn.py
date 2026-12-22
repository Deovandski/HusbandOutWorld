"""The start of a build warning: on GitHub it shows on the run's page, elsewhere it's plain text."""
import os

WARN = '::warning::' if os.environ.get('GITHUB_ACTIONS') else 'warning: '
