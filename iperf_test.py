import parser

MIN_TRANSFER = 2    # МБайт
MIN_BITRATE = 20    # Мбіт/с


class TestSuite():

    def test_iperf3_client_connection(self, client):
        output, error = client
        assert not error, f'iperf3 повернув помилку: {error.strip()}'

        intervals = parser.parser(output)
        assert intervals, 'У виводі iperf3 немає жодного інтервалу'

        for value in intervals:
            name = f"Інтервал {value['Interval']}"
            assert value['Transfer'] > MIN_TRANSFER, \
                f"{name}: Transfer {value['Transfer']} МБайт <= {MIN_TRANSFER}"
            assert value['Bitrate'] > MIN_BITRATE, \
                f"{name}: Bitrate {value['Bitrate']} Мбіт/с <= {MIN_BITRATE}"
