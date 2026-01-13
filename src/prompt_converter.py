import os
import json

def convert_prompts_to_json():
    """prompts.txt 파일을 읽어 prompts.json으로 변환"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    txt_path = os.path.join(script_dir, 'prompts.txt')
    json_path = os.path.join(script_dir, 'prompts.json')

    prompts = {}
    current_key = None
    current_content = []

    with open(txt_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('## '):
                if current_key:
                    prompts[current_key] = '\n'.join(current_content).strip()
                current_key = line[3:].strip()
                current_content = []
            else:
                current_content.append(line.rstrip())

        if current_key:
            prompts[current_key] = '\n'.join(current_content).strip()

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(prompts, f, ensure_ascii=False, indent=2)

    return prompts

if __name__ == "__main__":
    convert_prompts_to_json()
