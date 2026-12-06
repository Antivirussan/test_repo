# Работа с локальным Git

## Ветки

- `main` хранит актуальную согласованную документацию проекта;
- `test` предназначена для проверки новых проектных материалов перед включением в основную версию;
- `release` предназначена для подготовки стабильного набора материалов и выпуска.

Названия веток не являются механизмом разграничения прав. Права участников, защита веток и правила ревью на GitHub настраиваются отдельно. В рамках этой работы изменения не отправляются на GitHub.

## Сценарий изменения документации

```sh
git status
git switch test
git add docs/design.md docs/models docs/wbs.csv
git commit -m "docs: add information system design"
git log --oneline --decorate
git switch main
git merge --no-ff test
git switch release
git log --graph --oneline --all
```

Перед началом следует задать локальные имя и адрес автора через `git config --local user.name` и `git config --local user.email`. `git status` показывает состояние рабочей папки; `git add` готовит выбранные файлы; `git commit` сохраняет контрольную точку; `git merge` объединяет историю ветки; `git log` показывает историю.

Для временного отвлечения незакоммиченных изменений используются `git stash push -m "описание"`, `git stash list` и `git stash pop`. Для работы с удалённым репозиторием применяются `git remote -v`, `git fetch`, `git pull`, `git push` и `git clone`. Команды обмена изменениями описаны для полноты методики, но в этой работе публикация не выполняется.
