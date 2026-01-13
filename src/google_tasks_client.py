import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/tasks']

def get_tasks_service():
    """Google Tasks API 서비스 객체 반환"""
    creds = None
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    token_path = os.path.join(project_root, 'token.json')
    credentials_path = os.path.join(project_root, 'credentials.json')

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"credentials.json 파일이 필요합니다.\n"
                    f"Google Cloud Console에서 OAuth 2.0 클라이언트 ID를 생성하고\n"
                    f"credentials.json 파일을 {project_root}에 저장하세요."
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, 'w') as token:
            token.write(creds.to_json())

    return build('tasks', 'v1', credentials=creds)

def get_task_lists(service):
    """모든 태스크 리스트 반환"""
    results = service.tasklists().list().execute()
    return results.get('items', [])

def get_default_task_list(service):
    """기본 태스크 리스트 ID 반환"""
    task_lists = get_task_lists(service)
    if task_lists:
        return task_lists[0]['id']
    return None

def create_task(service, task_list_id: str, title: str, notes: str = None, due: str = None):
    """새 태스크 생성"""
    task_body = {
        'title': title,
        'status': 'needsAction'
    }

    if notes:
        task_body['notes'] = notes

    if due:
        task_body['due'] = due

    result = service.tasks().insert(tasklist=task_list_id, body=task_body).execute()
    return result

def list_tasks(service, task_list_id: str):
    """태스크 리스트의 모든 태스크 반환"""
    results = service.tasks().list(tasklist=task_list_id).execute()
    return results.get('items', [])
