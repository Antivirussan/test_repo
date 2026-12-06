# Локальная работа с Git

## Ветки проекта

- `main` — основная ветка; сюда включаются проверенные изменения проекта.
- `test` — ветка для проверки документации и будущего программного продукта перед включением в `main`.
- `release` — ветка подготовки стабильного учебного результата и материалов выпуска.

Ветки существуют локально. Публикация изменений на GitHub в рамках текущей работы не выполняется. Наличие ветки само по себе не задаёт права доступа; управление участниками и защита веток на GitHub требуют отдельной настройки.

## Основные команды

```sh
git config --local user.name "Имя Фамилия"
git config --local user.email "email@example.com"
git status
git add README.md docs/
git commit -m "docs: describe equipment inventory project"
git switch -c test
# выполнить проверку и зафиксировать результат
git add .
git commit -m "test: review project materials"
git switch main
git merge --no-ff test
git log --graph --oneline --all
git stash push -m "temporary changes"
git stash list
git stash pop
```

`git add` подготавливает изменения, `git commit` сохраняет контрольную точку. `git stash` временно убирает незакоммиченные изменения; `pop` возвращает их. `git merge` включает историю ветки в текущую ветку.

Для подключения удалённого репозитория и обмена изменениями применяются `git remote add`, `git fetch`, `git pull`, `git push` и `git clone`. Эти команды в текущей работе не выполняются, чтобы не публиковать проект.
