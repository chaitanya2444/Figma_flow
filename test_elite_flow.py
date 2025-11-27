import requests
import time

API_BASE = 'http://localhost:8000/api/v1'


def create_user():
    resp = requests.post(f'{API_BASE}/users/', json={'name': 'Test User', 'email': f'test{int(time.time())}@example.com'})
    resp.raise_for_status()
    return resp.json()['id']


def create_project(user_id, figma_url, project_name):
    resp = requests.post(f'{API_BASE}/projects/', json={'user_id': user_id, 'figma_link': figma_url, 'project_name': project_name})
    resp.raise_for_status()
    return resp.json()['id']


def trigger_generation(project_id):
    # parse figma, generate flow, generate pdf
    for step in ['figma/parse', 'generate/flow', 'generate/pdf']:
        url = f'{API_BASE}/{step}/{project_id}'
        r = requests.post(url)
        r.raise_for_status()
        print(f'Triggered {step}')


def wait_for_completion(project_id, timeout=180):
    start = time.time()
    while time.time() - start < timeout:
        r = requests.get(f'{API_BASE}/generate/{project_id}/progress')
        data = r.json()
        print('Progress:', data)
        if data.get('percentage', 0) >= 100:
            return True
        time.sleep(2)
    return False


def download_pdf(project_id, dest_path='elite_architecture.pdf'):
    r = requests.get(f'{API_BASE}/projects/{project_id}/download', stream=True)
    if r.status_code == 200:
        with open(dest_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        print('PDF downloaded to', dest_path)
    else:
        print('Download failed, status', r.status_code, r.text)


if __name__ == '__main__':
    user_id = create_user()
    # Use the user‑provided Figma link
    figma_link = 'https://www.figma.com/design/7uIttMBAbouYtaeGMOmt3V/Untitled?m=auto'
    project_id = create_project(user_id, figma_link, 'Test Elite Architecture')
    print('Created project ID:', project_id)
    trigger_generation(project_id)
    print('Waiting for PDF generation...')
    if wait_for_completion(project_id):
        download_pdf(project_id)
    else:
        print('Generation did not complete in time')
