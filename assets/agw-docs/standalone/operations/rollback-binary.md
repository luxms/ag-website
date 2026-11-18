Запустите скрипт снова, указав версию, с которой вы обновились.

```sh
curl -sL {{< reuse "agw-docs/standalone/install-url.md" >}} | bash -s -- --version v$OLD_VERSION
```
