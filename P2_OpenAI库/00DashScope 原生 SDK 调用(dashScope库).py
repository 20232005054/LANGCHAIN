import dashscope
from dashscope import Generation
from http import HTTPStatus
import os

# 设置 API Key
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")

def call_with_stream():
    # 使用 dashscope.Generation.call 进行调用
    responses = Generation.call(
        model='qwen-max',  # 替换为你需要的模型，如 qwen-turbo, qwen-plus
        messages=[
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            {'role': 'user', 'content': '你是谁，能做什么？'}
        ],
        result_format='message',  # 设置输出格式为 message
        stream=True,               # 开启流式输出
        incremental_output=True    # 增量式输出，类似 OpenAI 的 delta 模式
    )

    for response in responses:
        if response.status_code == HTTPStatus.OK:
            # 官方 SDK 的流式内容在 output.choices[0].message.content 中
            print(response.output.choices[0].message.content, end='', flush=True)
        else:
            print(f'错误代码: {response.code}, 错误信息: {response.message}')

if __name__ == '__main__':
    call_with_stream()