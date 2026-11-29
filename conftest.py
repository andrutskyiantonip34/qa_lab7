"""Фікстури для iperf3-тестів.

Параметри можна перевизначити змінними оточення, наприклад:
    SSH_PASSWORD=... pytest -v
    IPERF_BITRATE=15M pytest -v      # обмежити швидкість клієнта
    CLIENT_PORT=5202 pytest -v       # клієнт стукає не на той порт
"""
import os
import subprocess
import time

import paramiko
import pytest

# Дані сервера (PC2) для підключення по ssh і підняття iperf3-сервера
server_ip = os.getenv('SERVER_IP', '10.0.0.10')
username = os.getenv('SSH_USER', 'anton')
password = os.getenv('SSH_PASSWORD', '')
ssh_port = int(os.getenv('SSH_PORT', '22'))
ssh_key = os.getenv('SSH_KEY') or None

server_port = os.getenv('SERVER_PORT', '5201')
client_port = os.getenv('CLIENT_PORT', server_port)
bitrate = os.getenv('IPERF_BITRATE', '')


@pytest.fixture(scope='function')
def server():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(server_ip, port=ssh_port, username=username,
                password=password or None, key_filename=ssh_key,
                look_for_keys=ssh_key is None and not password, timeout=10)

    # echo $$ дає PID оболонки, exec замінює її на iperf3 - так PID стає PID сервера.
    # -1: обслужити одного клієнта і завершитися.
    # --forceflush: без нього iperf3 буферизує вивід, і рядок "Server listening"
    # не дійде до нас, поки сервер не завершиться.
    stdin, stdout, stderr = ssh.exec_command(
        f'echo $$; exec iperf3 -s -1 -p {server_port} --forceflush', timeout=5)
    pid = stdout.readline().strip()

    # Чекаємо, поки сервер почне слухати порт або завершиться з помилкою
    error = ''
    deadline = time.time() + 5
    try:
        while time.time() < deadline:
            line = stdout.readline()
            if 'Server listening' in line:
                break
            if stdout.channel.exit_status_ready():
                error = stderr.read().decode().strip() or line.strip()
                break
        else:
            error = 'iperf3-сервер не запустився за 5 с'
    except TimeoutError:
        error = 'iperf3-сервер не відповів за 5 с'

    yield error

    # teardown
    if not stdout.channel.exit_status_ready():
        ssh.exec_command(f'kill {pid}')
    ssh.close()


@pytest.fixture(scope='function')
def client(server):
    cmd = ['iperf3', '-c', server_ip, '-p', client_port, '-i', '1']
    if bitrate:
        cmd += ['-b', bitrate]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True)
    output, error = process.communicate()
    if server:
        error = f'server: {server}\n{error}'
    return output, error
