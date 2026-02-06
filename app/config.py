import json
import os
from pathlib import Path
from typing import Optional


BASE_DIR = Path(__file__).resolve().parent.parent


def get_secret(
    key: str,
    default_value: Optional[str] = None,
    json_path: str = str(BASE_DIR / "secrets.json"),
):
    # 환경 변수를 먼저 확인
    env_value = os.getenv(key)
    if env_value:
        return env_value
    
    # secrets.json 파일이 존재하는지 확인
    if os.path.exists(json_path):
        try:
            with open(json_path) as f:
                secrets = json.loads(f.read())
            try:
                return secrets[key]
            except KeyError:
                pass
        except (json.JSONDecodeError, IOError):
            pass
    
    # 기본값이 있으면 반환
    if default_value:
        return default_value
    
    # 모든 방법이 실패하면 오류 발생
    raise EnvironmentError(f"Set the {key} environment variable or add it to secrets.json file.")


MONGO_DB_NAME = get_secret("MONGO_DB_NAME")
MONGO_URL = get_secret("MONGO_URL")
NAVER_API_ID = get_secret("NAVER_API_ID")
NAVER_API_SECRET = get_secret("NAVER_API_SECRET")

if __name__ == "__main__":
    world = get_secret("hello")
    print(world)
