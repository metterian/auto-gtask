import openai
from datetime import datetime
import pytz
import json
import os
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
from pprint import pprint
import time
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import langid

from prompt_converter import convert_prompts_to_json
from google_tasks_client import get_tasks_service, get_default_task_list, create_task

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

def detect_language(text):
    """텍스트 언어 감지"""
    langid.set_languages(['ko', 'en'])
    lang = langid.classify(text)
    lang_name = {
        'ko': '한국어',
        'en': '영어',
        'ja': '일본어',
        'zh': '중국어'
    }
    return lang_name.get(lang[0], '한국어')

class GoogleTask(BaseModel):
    """Google Tasks API 스키마"""
    title: str
    notes: Optional[str] = None
    due: Optional[str] = None
    status: str = "needsAction"

def load_prompts():
    """프롬프트 로드"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(script_dir, 'prompts.json')
    convert_prompts_to_json()

    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def generate_task_from_text(text: str) -> GoogleTask:
    """텍스트에서 Google Task 생성"""
    prompts = load_prompts()
    current_time = datetime.now(pytz.utc).isoformat()
    language = detect_language(text)
    client = openai.OpenAI()

    start_time = time.time()
    completion = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": prompts['SYSTEM'].format(
                current_time=current_time,
                language=language
            )},
            {"role": "user", "content": prompts['USER'].format(text=text)}
        ],
        response_format=GoogleTask
    )

    extracted_info = json.loads(completion.choices[0].message.content)
    pprint(extracted_info)
    end_time = time.time()
    print(f"처리 시간: {end_time - start_time:.2f}초")

    return GoogleTask(**extracted_info)

def add_task_to_google(task: GoogleTask) -> dict:
    """Google Tasks에 태스크 추가"""
    service = get_tasks_service()
    task_list_id = get_default_task_list(service)

    if not task_list_id:
        raise ValueError("태스크 리스트를 찾을 수 없습니다.")

    result = create_task(
        service=service,
        task_list_id=task_list_id,
        title=task.title,
        notes=task.notes,
        due=task.due
    )

    return result

def process_text_to_google_task(text: str) -> dict:
    """텍스트를 Google Task로 변환하고 추가"""
    task = generate_task_from_text(text)
    result = add_task_to_google(task)
    return result

if __name__ == "__main__":
    text = """
    내일 오후 3시까지 특허 명세서 검토 완료하기
    - P25-00159-KR01 건
    - 청구항 및 도면 확인
    - 정원경님께 피드백 전달
    """

    task = generate_task_from_text(text)
    print(f"\n생성된 태스크:")
    print(f"  제목: {task.title}")
    print(f"  메모: {task.notes}")
    print(f"  마감일: {task.due}")
