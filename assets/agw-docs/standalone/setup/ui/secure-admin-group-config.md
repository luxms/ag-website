1. Добавьте правила в раздел `ui.policies`, содержащий политику аутентификации. При установке Helm это раздел `config.ui.policies` файла значений.

   ```yaml
   ui:
     policies:
       authorization:
         rules:
         - allow: '"agentgateway-admins" in jwt.groups'
         - allow: 'request.method == "GET"'
         - allow: 'request.path.startsWith("/api/logs/") || request.path == "/api/cel"'
   ```

2. Примените изменение. Agentgateway перечитывает раздел `ui` файла конфигурации без перезапуска. При установке Helm обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}
