import asyncio
import random
import socket


async def http_t(url: str, delay: int):
    host = "httpbin.org"
    port = 80
    path = f"/delay/{delay}"
    loop = asyncio.get_running_loop()
    try:
        ip = socket.gethostbyname(host)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setblocking(False)
        await loop.sock_connect(sock, (ip, port))
        request = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}\r\n"
            f"Connection: close\r\n\r\n"
        )
        await loop.sock_sendall(sock, request.encode())
        while True:
            data = await loop.sock_recv(sock, 1024)
            if not data:
                break
        # Закриваємо сокет після завершення роботи
        sock.close()
        return url
    except Exception as e:
        return f"{url} ERROR: {e}"

async def main():
    base_url = "http://httpbin.org/delay/"
    tasks = []
    # 1. Створюємо 10 асинхронних тасків
    for _ in range(10):
        delay = random.randint(1, 10)      # Випадкова затримка 1–10 сек
        url = f"{base_url}{delay}"
        # Створюємо та запускаємо таск
        task = asyncio.create_task(http_t(url, delay))
        task.url = url
        tasks.append(task)
    # Множини для відстеження стану тасків
    pending = set(tasks)   # Таски, які ще виконуються
    done = set()           # Завершені таски
    # 2. Контроль виконання кожні 2 секунди
    while pending:
        finished, pending = await asyncio.wait(
            pending,
            timeout=2,                              # Перевірка кожні 2 секунди
            return_when=asyncio.FIRST_COMPLETED
        )
        # Додаємо завершені таски
        done |= finished
        print("\n" + "-----------------------------")
        print("PENDING (ще не відповіли):")
        for task in pending:
            print(f"  {task.url}")
        print("\nDONE (відповіли):")
        for task in done:
            print(f"  {task.result()}")
        print("-----------------------------")
    print("\nУсі запити завершені")

if __name__ == "__main__":
    asyncio.run(main())
