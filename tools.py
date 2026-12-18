from storage import load_data, save_data


def success(**data):
    return {"ok": True, "data": data}


def failure(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def find(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def valid_amount(value):
    return type(value) is int and value >= 0


def next_id(records, prefix):
    used = {record["id"] for record in records}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def get_company_budget(company_id: str) -> dict:
    """회사 이름과 가용 예산을 조회한다."""
    # TODO(Q1): 회사 ID로 검색해 회사명과 가용 예산을 조회한다.
    # raise NotImplementedError("get_company_budget 구현 필요")
    data = load_data()                               # 저장된 전체 데이터 읽기
    company = find(data["companies"], company_id)    # ID가 같은 회사 찾기, 없으면 None
    if company is None:                              # 예: "COMP-999"
        return failure("NOT_FOUND", "등록되지 않은 회사 ID입니다.")  # → 'ok': False
    return success(                                  # 예: "COMP-001" → 'ok': True
        company_id=company["id"],                    # → 'COMP-001'
        name=company["name"],                        # → 회사명
        available_budget=company["available_budget"] # → 3000000
    )

def calculate_budget(company_id: str, estimated_cost: int) -> dict:
    """예상 비용을 반영한 잔액과 집행 가능 여부를 계산한다."""
    if not valid_amount(estimated_cost):             # 음수·정수 아님 차단, 예: -1000000
        return failure("INVALID_INPUT", "예상 비용은 0 이상의 정수여야 합니다.")
    data = load_data()                               # 전체 데이터 읽기
    company = find(data["companies"], company_id)    # 회사 찾기, 없으면 None
    if company is None:                              # 예: "COMP-999"
        return failure("NOT_FOUND", "등록되지 않은 회사 ID입니다.")
    budget = company["available_budget"]             # 3000000
    remaining = budget - estimated_cost              # 3000000 - 3500000 = -500000
    return success(
        available_budget=budget,                     # → 3000000
        estimated_cost=estimated_cost,               # → 3500000
        remaining_budget=remaining,                  # → -500000
        can_execute=remaining >= 0                   # → False
    )

def create_task(company_id: str, title: str, priority: str) -> dict:
    """회사에 TODO 업무를 등록한다. 우선순위는 LOW, MEDIUM, HIGH다."""
    # TODO(Q3): 회사·제목·우선순위를 확인한 뒤 TODO 업무를 추가한다.
    # raise NotImplementedError("create_task 구현 필요")
    data = load_data()                                    # 1. 전체 데이터 읽기
    company = find(data["companies"], company_id)    # 2. ID로 회사 찾기
    if company is None:                              # 예: "COMP-999"
        return failure("NOT_FOUND", "등록되지 않은 회사 ID입니다.")      # 3. 못 찾음 코드
    if not title.strip():                             # 4. 앞뒤 공백 제거, "   " → ""
        return failure("INVALID_INPUT", "제목을 입력해야 합니다.")
    if priority not in ("LOW", "MEDIUM", "HIGH"):      # 5. 이 안에 없으면 (두 단어)
        return failure("INVALID_INPUT", "우선순위는 LOW, MEDIUM, HIGH 중 하나여야 합니다.")  # 6. 잘못된 입력 코드
    task = {
        "id": next_id(data["tasks"], "TASK"),        # 7. 새 번호 만들기 → "TASK-002"
        "company_id": company_id,                    # → "COMP-001"
        "title": title,                              # → "시장조사"
        "priority": priority,                        # → "HIGH"
        "status": "TODO"                             # 8. 초기 상태
    }
    data["tasks"].append(task)                       # 9. 목록 끝에 추가, 1건 → 2건
    save_data(data)                                  # 10. 파일에 저장
    return success(**task)                           # → {'ok': True, 'data': {...}}




DOMAIN_TOOLS = (get_company_budget, calculate_budget, create_task)


