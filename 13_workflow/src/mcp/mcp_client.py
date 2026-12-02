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


if __name__ == "__main__":
    asyncio.run(main())