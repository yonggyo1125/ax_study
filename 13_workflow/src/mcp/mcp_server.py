from fastmcp import FastMCP

mcp = FastMCP("CampusMCPServer")


@mcp.resource("campus://academic-calendar")
def get_academic_calendar() -> str:
    """캠퍼스 학사일정 정보를 제공하는 정적 리소스입니다."""
    return (
        "[2026학년도 1학기 학사일정 안내]\n"
        "- 수강신청 정정 기간: 3월 2일 ~ 3월 8일\n"
        "- 중간고사 기간: 4월 20일 ~ 4월 25일\n"
        "- 축제 기간: 5월 13일 ~ 5월 15일\n"
        "- 기말고사 기간: 6월 15일 ~ 6월 20일"
    )

@mcp.prompt("grade_appeal_advisor")
def grade_appeal_advisor(subject_name: str, reason: str) -> str:
    """성적 이의신청 상담을 위한 프롬프트 템플릿을 생성합니다."""
    return (
        f"당신은 대학 학사지도 전문 상담사입니다.\n"
        f"학생이 '{subject_name}' 과목에 대해 다음과 같은 사유로 성적 이의신청을 준비 중입니다:\n"
        f" 사유: \"{reason}\"\n\n"
        f"교수님께 정중하면서도 논리적으로 의사를 전달할 수 있는 이의신청 이메일 초안과 주의사항을 작성해 주세요."
    )

@mcp.tool()
def calculate_student_discount(price: int, discount_rate: float = 0.2) -> str:
    """
    상품 원가와 할인율을 전달받아 최종 할인 금액과 결제 금액을 계산하는 도구입니다.
    대학생 할인이나 프로모션 계산이 필요할 때 사용합니다.
    """
    discount_amount = int(price * discount_rate)
    final_price = price - discount_amount
    return f"원가: {price}원 | 할인액: {discount_amount}원 | 최종 결제액: {final_price}원"

@mcp.tool()
def get_facility_hours(facility_name: str) -> str:
    """
    대학 캠퍼스 내 주요 편의시설의 운영 시간을 조회하는 읽기 전용 도구입니다.
    도서관, 학생식당, 체육관 등의 운영 정보를 조회할 때 사용합니다.
    """
    schedule_data = {
        "중앙도서관": "09:00 ~ 22:00 (연중무휴)",
        "학생식당": "11:30 ~ 19:00 (주말 휴무)",
        "체육관": "06:00 ~ 21:00 (일요일 휴무)"
    }
    return schedule_data.get(facility_name, f"'{facility_name}' 시설 정보를 찾을 수 없습니다.")

@mcp.tool()
def calculate_average_grade(scores: list[float]) -> str:
    """
    시험 점수 목록을 전달받아 총점과 평균을 계산하는 도구입니다.
    목록이 비어 있거나 연산 오류가 발생하면 안전한 에러 문구를 반환합니다.
    """
    try:
        if not scores:
            raise ValueError("점수 목록이 비어 있습니다.")
        total = sum(scores)
        average = total / len(scores)
        return f"총점: {total}점 | 평균: {average:.2f}점"
    except Exception as error:
        # 프로세스 중단 없이 안전하게 오류 메시지를 반환합니다.
        return f"처리 오류 안내: {str(error)}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8000)