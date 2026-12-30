from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

hostName = "localhost" # Адрес для доступа по сети
serverPort = 8080 # Порт для доступа по сети

class MyServer(BaseHTTPRequestHandler):
    """
        Специальный класс, который отвечает за
        обработку входящих запросов от клиентов
    """

    def do_GET(self):
        """ Метод для обработки входящих GET-запросов """

        try:
            with open("contacts_remote.html", "r", encoding="utf-8") as html_file:
                html_content = html_file.read()
        except UnicodeDecodeError as e:
            print(f"Ошибка: {e}")
            self.send_error(500, "Server Error")
            return
        except FileNotFoundError as e:
            print(f"Ошибка: {e}")
            self.send_error(500, "Server Error")
            return
        if not html_content:
            self.send_response(500)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h2>500 Server Error</h2>".encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(bytes(html_content, "utf-8"))  # Тело ответа


    def do_POST(self):
        """Метод для обработки POST-запросов"""

        try:
            content_length = int(self.headers.get("Content-Length", 0))
            post_data_bytes = self.rfile.read(content_length)
            post_data_str = post_data_bytes.decode("utf-8")
            parsed_data = parse_qs(post_data_str)
        except ValueError as e:
            print(f"Ошибка в данных: {e}")
            self.send_error(400, "Bad Request")
            return
        except UnicodeDecodeError as e:
            print(f"Ошибка в данных: {e}")
            self.send_error(400, "Bad Request")
            return
        except Exception as e:
            print(f"Непредвиденная ошибка сервера: {e}")
            self.send_error(500, "Something went wrong")
            return
        if not parsed_data:
            self.send_response(400)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(
                "<h2>400 Error occurred (empty data).</h2>".encode("utf-8")
            )
        if parsed_data:
            required_fields = ["user_name", "user_email", "user_message"]
            all_filled = all(
                parsed_data.get(field, [""])[0].strip() for field in required_fields
            )
            if not all_filled:
                self.send_error(400, "Bad Request: incorrect data")
            else:
                print("Получены данные из формы:", parsed_data)
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(
                    "<h2>Спасибо! Ваше сообщение отправлено.</h2>".encode("utf-8")
                )


if __name__ == "__main__":
    # Инициализация веб-сервера, который будет по заданным параметрам в сети
    # принимать запросы и отправлять их на обработку специальному классу, который был описан выше
    webServer = HTTPServer((hostName, serverPort), MyServer)
    print("Server started http://%s:%s" % (hostName, serverPort))

    try:
        # Cтарт веб-сервера в бесконечном цикле прослушивания входящих запросов
        webServer.serve_forever()
    except KeyboardInterrupt:
        # Корректный способ остановить сервер в консоли через сочетание клавиш Ctrl + C
        pass

    # Корректная остановка веб-сервера, чтобы он освободил адрес и порт в сети, которые занимал
    webServer.server_close()
    print("Server stopped.")