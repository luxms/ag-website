3. Запустите скрипт установки с целевой версией. Замените `<version>` любым тегом релиза со [страницы релизов agentgateway](https://github.com/agentgateway/agentgateway/releases), например `v1.7.0`. Версия должна начинаться с `v`; скрипт добавит префикс, если вы его пропустите.

   {{< tabs >}}
   {{% tab name="Определённая версия" %}}
   ```sh
   curl -sL https://agentgateway.dev/install | bash -s -- --version $NEW_VERSION
   ```
   {{% /tab %}}
   {{% tab name="Последний релиз" %}}
   Без флага `--version` скрипт устанавливает самую новую стабильную версию, пропуская черновики и предварительные релизы.

   ```sh
   curl -sL https://agentgateway.dev/install | bash
   ```
   {{% /tab %}}
   {{% tab name="Другой каталог установки" %}}
   По умолчанию скрипт записывает файлы в `/usr/local/bin` с помощью `sudo`. Для установки в другой каталог задайте `AGENTGATEWAY_INSTALL_DIR`. Если пользователь уже имеет права записи в этот каталог, передайте `--no-sudo`.

   ```sh
   curl -sL https://agentgateway.dev/install | \
     AGENTGATEWAY_INSTALL_DIR="$HOME/.local/bin" bash -s -- --no-sudo --version $NEW_VERSION
   ```
   {{% /tab %}}
   {{< /tabs >}}

   Пример вывода, в котором скрипт сообщает о предстоящем изменении:

   ```txt
   agentgateway v1.7.0 is available. Changing from version 1.6.0.
   Downloading https://github.com/agentgateway/agentgateway/releases/download/v1.7.0/agentgateway-linux-amd64
   Verifying checksum... Done.
   Preparing to install agentgateway into /usr/local/bin
   agentgateway installed into /usr/local/bin/agentgateway
   ```

