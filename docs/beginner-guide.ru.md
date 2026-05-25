# Codex TaskOS: инструкция для новичков

Эта инструкция для людей, которые впервые запускают проект с Codex TaskOS.
Цель простая: получить понятные документы, список задач, автодашборд и правило
"один чат Codex делает одну готовую задачу".

## Что получится в проекте

После настройки в вашем проекте появятся:

- `docs/PRD.md` - что строим, для кого, зачем, что входит в MVP.
- `docs/architecture.md` - как это технически устроено.
- `docs/roadmap.md` - порядок этапов.
- `tasks.json` - главный список задач и зависимостей.
- `docs/kanban.md` - сгенерированная доска задач.
- `docs/task-board.html` - локальный HTML-дашборд, который можно открыть в браузере.
- `scripts/taskctl.py` - команда для выбора, завершения и синхронизации задач.
- `AGENTS.md` - правила для Codex-агентов в этом проекте.

Важно: `tasks.json` - источник правды. Дашборд и kanban только генерируются из него.

## Роли

Есть две обычные роли:

- Владелец проекта: отвечает на продуктовые и технические вопросы, принимает решения.
- Codex: помогает создать документы, разбить работу на задачи, выбрать следующую задачу,
  реализовать ее и проверить результат.

## Шаг 1. Установите TaskOS

Откройте терминал в папке `codex-taskos` и выполните:

```powershell
python -m pip install -e .
```

Проверьте, что команда доступна:

```powershell
taskos --help
```

Если команда не найдена, можно запускать так:

```powershell
python -m taskos --help
```

## Шаг 2. Откройте ваш новый проект

Перейдите в папку проекта, который хотите настроить:

```powershell
cd C:\path\to\my-project
```

Если проекта еще нет, сначала создайте папку и перейдите в нее:

```powershell
mkdir my-project
cd my-project
```

## Шаг 3. Инициализируйте TaskOS

В папке вашего проекта выполните:

```powershell
taskos init --project-name "My Project"
```

Замените `My Project` на название вашего проекта.

Если вы запускаете прямо из репозитория `codex-taskos`, можно так:

```powershell
python -m taskos init --root C:\path\to\my-project --project-name "My Project"
```

После этого проверьте состояние:

```powershell
python scripts/taskctl.py doctor
```

## Шаг 4. Попросите Codex составить план

В Codex откройте чат в папке вашего проекта и попросите:

```text
Используй skill codex-taskos-project. Помоги настроить TaskOS для этого проекта:
сначала задай продуктовые и технические вопросы, затем создай PRD, architecture,
roadmap, tasks.json и дашборд.
```

Codex должен сначала уточнить продуктовую часть:

- кто пользователь;
- какую проблему решаем;
- что входит в MVP;
- какие сценарии важны;
- как понять, что MVP работает.

Потом техническую часть:

- какой стек;
- где база данных;
- какие интеграции;
- какие переменные окружения нужны;
- как запускать тесты;
- какие проверки должны быть настоящими, а не для галочки.

Если вы не знаете ответ, так и скажите. Codex должен записать это как assumption
или open question, а не притворяться, что решение уже принято.

## Шаг 5. Проверьте документы

Откройте и быстро прочитайте:

- `docs/PRD.md`
- `docs/architecture.md`
- `docs/roadmap.md`
- `tasks.json`

Проверьте простые вещи:

- задачи действительно ведут к MVP;
- нет задач "улучшить что-нибудь" без результата;
- у задач есть acceptance criteria;
- у задач есть test steps;
- зависимости выглядят логично.

## Шаг 6. Синхронизируйте дашборд

Запустите:

```powershell
python scripts/taskctl.py validate
python scripts/taskctl.py sync
```

Откройте в браузере:

```text
docs/task-board.html
```

Оранжевые карточки - это задачи, которые уже можно брать в работу.

## Шаг 7. Как Codex выбирает следующую задачу

Для продолжения разработки откройте новый чат Codex в папке проекта и напишите:

```text
Продолжи implementation loop по AGENTS.md. Сделай одну следующую dependency-ready
задачу из tasks.json. Commit не делай.
```

Codex должен выполнить:

```powershell
python scripts/taskctl.py claim
```

Эта команда сама выберет следующую задачу, у которой выполнены зависимости.

Если нужно взять конкретную задачу:

```powershell
python scripts/taskctl.py claim TASK-001
```

## Шаг 8. Как завершать задачу

После реализации Codex должен запускать проверки. Минимум:

```powershell
python -m json.tool tasks.json
python scripts/taskctl.py validate
```

Для кода нужны проверки проекта: тесты, линтеры, typecheck, browser smoke,
интеграционные проверки - в зависимости от задачи.

Завершение задачи:

```powershell
python scripts/taskctl.py done TASK-001 --summary "Что сделано" --check "Какая проверка прошла"
```

Если задача заблокирована:

```powershell
python scripts/taskctl.py block TASK-001 --reason "Не хватает credentials для API" --check "Что было проверено"
```

Если задачу нужно вернуть обратно:

```powershell
python scripts/taskctl.py release TASK-001 --reason "Передаю обратно в очередь"
```

## Шаг 9. Как тестировать не для галочки

Для тестирования используйте skill `codex-taskos-testing`.

Пример запроса Codex:

```text
Используй skill codex-taskos-testing. Составь и реализуй проверку этой задачи
на реальных данных/схемах, с code coverage и покрытием бизнес-логики. Не заменяй
интеграции in-memory моками, если задача проверяет интеграцию.
```

Правило простое:

- чистую функцию можно тестировать unit-тестом;
- базу данных нужно проверять на реальной схеме или migration-built test DB;
- API нужно проверять через реальную app wiring;
- внешние сервисы нужно проверять через sandbox/live smoke, если это часть задачи;
- если настоящая проверка невозможна, задачу нужно блокировать, а не отмечать done.

## Шаг 10. Что нельзя делать

- Не редактируйте `docs/kanban.md` вручную.
- Не редактируйте `docs/task-board.html` вручную.
- Не ставьте статус `ready` в `tasks.json`; он вычисляется автоматически.
- Не отмечайте задачу `done`, если проверка была только на фейковых данных,
  а задача должна работать с реальной схемой или интеграцией.
- Не коммитьте `.env`, API keys, service keys, пароли и приватные credentials.

## Полезные команды

Показать готовые к работе задачи:

```powershell
python scripts/taskctl.py ready
```

Взять следующую задачу:

```powershell
python scripts/taskctl.py claim
```

Синхронизировать kanban и dashboard:

```powershell
python scripts/taskctl.py sync
```

Проверить состояние проекта:

```powershell
python scripts/taskctl.py doctor
```

Автоматически обновлять dashboard при изменении `tasks.json`:

```powershell
python scripts/taskctl.py watch --interval 2
```

## Самый короткий сценарий

1. Установите TaskOS: `python -m pip install -e .`
2. В проекте выполните: `taskos init --project-name "My Project"`
3. Попросите Codex использовать `codex-taskos-project`.
4. Ответьте на продуктовые и технические вопросы.
5. Проверьте `docs/PRD.md`, `docs/architecture.md`, `docs/roadmap.md`, `tasks.json`.
6. Выполните: `python scripts/taskctl.py sync`
7. Откройте: `docs/task-board.html`
8. Для работы над задачей попросите Codex продолжить loop по `AGENTS.md`.
9. Для серьезной проверки попросите Codex использовать `codex-taskos-testing`.
