# Run the whole pipeline in order
import subprocess
import sys

STEPS = ['clean_data', 'eda', 'make_findings', 'review_sentiment', 'train_model',
         'compare_models', 'error_analysis', 'revenue_simulation', 'export_dashboard_data']

for step in STEPS:
    print('Running', step)
    result = subprocess.run([sys.executable, f'src/{step}.py'])
    if result.returncode != 0:
        print('Stopped, this step failed:', step)
        break
else:
    print('Pipeline finished')