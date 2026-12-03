# Політика версіонування StudyTasks

## SemVer
Формат: `MAJOR.MINOR.PATCH`.
- MAJOR — несумісні зміни публічних команд або формату даних без зворотної сумісності.
- MINOR — нова функціональність зі збереженням сумісності.
- PATCH — сумісне виправлення помилки.
- `0.y.z` — етап початкової розробки; перша стабільна версія — `1.0.0`.

| Версія | Зміни | Статус |
|---|---|---|
| 0.1.0 | Додавання та перегляд, JSON | Планова ітерація 1 |
| 0.2.0 | Завершення та видалення | Планова ітерація 2 |
| 1.0.0 | Базова функціональність, тести, документація | Демонстраційний реліз |
| 1.1.0 | Дедлайни | Запланований приклад MINOR |
| 1.1.1 | Виправлення перевірки дедлайну | Запланований приклад PATCH |
| 2.0.0 | Несумісна зміна формату даних без міграції | Приклад MAJOR, не реалізовано |

## Спрощений GitFlow
- `main` — стабільні релізи.
- `develop` — інтеграція змін.
- `feature/*` — окремі функції; створюються від develop і зливаються назад після перевірки.
- `hotfix/*` — термінові виправлення від main, потім merge у main і develop.
- Окремі `release/*` не використовуються у малому проєкті: підготовка релізу відбувається в develop.

## Приклад команд Git
```bash
git checkout develop
git checkout -b feature/add-list
# Додати/відредагувати app.py і test_app.py
git add app.py test_app.py
git commit -m "feat(tasks): add and list tasks"
git push -u origin feature/add-list
# Після перевірки змін:
git checkout develop
git merge --no-ff feature/add-list -m "Merge feature/add-list"
git push origin develop
```
Аналогічно створюється `feature/complete-delete` від оновленого develop. Після тестів, оновлення CHANGELOG.md та release notes:
```bash
git checkout main
git merge --no-ff develop -m "Release 1.0.0"
git tag -a v1.0.0 -m "Release 1.0.0"
git push origin main
git push origin v1.0.0
```

## Правила релізу
1. Перевірити тести й чекліст, виконати review (у навчальній роботі — самоперевірку, якщо немає другого учасника).
2. Оновити CHANGELOG.md та підготувати release notes за RELEASE_TEMPLATE.md.
3. Об'єднати develop з main, створити анотований тег `vMAJOR.MINOR.PATCH` і опублікувати його.
4. Не змінювати вже опубліковані теги; виправлення оформлювати новою версією.
5. Формат комітів: `feat:`, `fix:`, `docs:`, `test:`, `chore:`; повідомлення описує одну логічну зміну.
