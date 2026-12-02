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



if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8000)