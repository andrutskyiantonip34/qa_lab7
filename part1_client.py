import subprocess
import sys

import parser

server_ip = '10.0.0.10'

MIN_TRANSFER = 2    # МБайт
MIN_BITRATE = 20    # Мбіт/с


def client(server_ip, *extra_args):
    cmd = ['iperf3', '-c', server_ip, '-i', '1', *extra_args]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True)
    output, error = process.communicate()
    return output, error


def main():
    ip = sys.argv[1] if len(sys.argv) > 1 else server_ip
    result, error = client(ip, *sys.argv[2:])

    if error:
        print(error.strip())
        sys.exit(1)

    result_list = parser.parser(result)
    print(f'Інтервалів отримано: {len(result_list)}')
    print(f'Інтервали, де Transfer > {MIN_TRANSFER} МБайт '
          f'і Bitrate > {MIN_BITRATE} Мбіт/с:')
    good = []
    for value in result_list:
        if value['Transfer'] > MIN_TRANSFER and value['Bitrate'] > MIN_BITRATE:
            print(value)
            good.append(value)

    # Автоматизований тест-кейс TC-01: всі інтервали мають відповідати порогам
    if result_list and len(good) == len(result_list):
        print('TC-01: PASSED')
    else:
        print(f'TC-01: FAILED ({len(result_list) - len(good)} з {len(result_list)} '
              f'інтервалів нижче порогу)')
        sys.exit(1)


if __name__ == '__main__':
    main()
