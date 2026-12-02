import asyncio
from mcp.client.streamable_http import streamable_http_client
from mcp.client.session import ClientSession

SERVER_URL = "http://127.0.0.1:8000/mcp"


async def main():
    async with streamable_http_client(SERVER_URL) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            # 세션 초기화
            await session.initialize() # mcp-session-id 

            # 도구 목록 조회
            tools = await session.list_tools()
            print(tools)

            # 도구 호출
            tool_res = await session.call_tool(
                "calculate_student_discount",
                arguments={"price": 60000, "discount_rate": 0.25}
            )

            print("== 호출 결과 ==")
            print(tool_res)

if __name__ == "__main__":
    asyncio.run(main())