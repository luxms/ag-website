Скачайте и установите исполняемый файл agentgateway. Вы также можете скачать его вручную со [страницы релизов agentgateway](https://github.com/agentgateway/agentgateway/releases/latest).

{{< tabs >}}
{{% tab name="Последний релиз" %}}

Чтобы установить последний релиз:

```sh
curl -sL {{< reuse "agw-docs/standalone/install-url.md" >}} | bash
```

Пример вывода:

```console
  % Total    % Received % Xferd  Average Speed   Time    Time     Time     Current
                                 Dload  Upload   Total   Spent   Left    Speed
100  8878  100  8878    0     0  68998      0 --:--:-- --:--:-- --:--:-- 69359

Downloading https://github.com/agentgateway/agentgateway/releases/download/v{{< reuse "agw-docs/versions/release-tag.md" >}}/agentgateway-darwin-arm64
Verifying checksum... Done.
Preparing to install agentgateway into /usr/local/bin
Password:
agentgateway installed into /usr/local/bin/agentgateway
```

{{% /tab %}}
{{% tab name="Определённая версия" %}}

Чтобы установить определённую версию, передайте флаг `--version`. Используйте любой тег релиза со [страницы релизов agentgateway](https://github.com/agentgateway/agentgateway/releases), например `v{{< reuse "agw-docs/versions/release-tag.md" >}}`. Версия должна начинаться с `v` (скрипт добавит `v`, если вы его пропустите).

```sh
curl -sL {{< reuse "agw-docs/standalone/install-url.md" >}} | bash -s -- --version v{{< reuse "agw-docs/versions/release-tag.md" >}}
```

{{% /tab %}}
{{% tab name="Ночная сборка" %}}
У ночной сборки нет тега релиза, и она не отображается на странице релизов. Каждая ночная сборка соответствует запуску ночного рабочего процесса GitHub Actions. Исполняемый файл нужно скачать из артефактов этого запуска.

1. Откройте [ночные сборки в GitHub Actions](https://github.com/agentgateway/agentgateway/actions/workflows/nightly.yml) и выберите нужный запуск.
2. Скопируйте идентификатор запуска из конца его URL, например `24873456345` из `https://github.com/agentgateway/agentgateway/actions/runs/24873456345`.
3. С помощью CLI `gh` скачайте артефакт с исполняемым файлом для вашей ОС. В примере используется macOS. Для других операционных систем замените `release-binary-mac` на `release-binary-linux`, `release-binary-linux-arm` или `release-binary-windows`.

   ```sh
   gh run download 24873456345 -R agentgateway/agentgateway -n release-binary-mac
   ```

4. Сделайте файл исполняемым и переместите его в каталог исполняемых файлов, как в следующем примере.
   
   ```sh
   chmod +x agentgateway
   sudo mv agentgateway /usr/local/bin/agentgateway
   ```

5. Убедитесь, что установлена ночная сборка. Строка версии ночной сборки имеет вид `0.0.0-alpha.<commit>`, а не тег релиза.

   ```sh
   agentgateway --version
   ```

   Пример вывода:
   ```json
   {
     "version": "0.0.0-alpha.813d7d0",
     "git_revision": "813d7d0ab4757db7c8ed5a639bc63c0bb20ac116",
     "rust_version": "1.95.0",
     "build_profile": "release",
     "build_target": "aarch64-apple-darwin"
   }
   ```

{{% /tab %}}
{{< /tabs >}}
