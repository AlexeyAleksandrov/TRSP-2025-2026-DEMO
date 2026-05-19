# Руководство по системе разрешений (Permissions-based RBAC)

## Что изменилось

В этой ветке система RBAC была модифицирована для работы с разрешениями вместо прямой проверки ролей.

## Основные изменения

### 1. Класс `Permissions` (models.py)

Добавлено перечисление всех возможных разрешений в системе:

```python
class Permissions(str, Enum):
    READ_USERS = "read:users"
    WRITE_USERS = "write:users"
    DELETE_USERS = "delete:users"
    READ_ADMIN = "read:admin"
    WRITE_ADMIN = "write:admin"
    READ_REPORTS = "read:reports"
    WRITE_REPORTS = "write:reports"
```

### 2. Класс `Role` (models.py)

Роль теперь содержит название и список разрешений:

```python
class Role(BaseModel):
    name: str
    permissions: list[str]
```

### 3. Модифицированный класс `User` (models.py)

Пользователь теперь имеет:
- `roles`: список ролей (как раньше)
- `permissions`: set разрешений (автоматически заполняется из ролей)
- `extra_permissions`: дополнительные разрешения сверх ролей

При создании объекта User автоматически:
1. Собираются все разрешения из всех ролей пользователя
2. Добавляются дополнительные разрешения из `extra_permissions`
3. Результат сохраняется в `permissions` (set для уникальности)

### 4. Реестр ролей `ROLES_REGISTRY` (db.py)

Определены три роли с разными наборами разрешений:

- **admin**: все разрешения в системе
- **moderator**: read + write для users и reports (без delete и admin)
- **user**: только read для users и reports

### 5. Тестовые пользователи (db.py)

- **admin** - роль `admin`, все разрешения
- **user** - роль `user`, только read разрешения
- **moderator** - роль `moderator`, read + write (без delete и admin)
- **special_user** - роль `user` + дополнительное разрешение `write:reports`

### 6. Декоратор `PermissionChecker` (rbac.py)

Теперь проверяет наличие разрешений у пользователя, а не ролей:

```python
@PermissionChecker([Permissions.WRITE_USERS])
async def write_users(current_user: User = Depends(get_current_user)):
    ...
```

### 7. Новые эндпоинты (main.py)

Добавлены эндпоинты для демонстрации всех разрешений:
- `/admin` - требует `read:admin`
- `/admin/write` - требует `write:admin`
- `/users` (GET) - требует `read:users`
- `/users` (POST) - требует `write:users`
- `/users/{id}` (DELETE) - требует `delete:users`
- `/reports` (GET) - требует `read:reports`
- `/reports` (POST) - требует `write:reports`

## Преимущества новой системы

1. **Гибкость**: можно выдавать дополнительные разрешения пользователю сверх его роли
2. **Гранулярность**: проверяется конкретное разрешение, а не роль целиком
3. **Масштабируемость**: легко добавлять новые разрешения и комбинации
4. **Централизация**: все разрешения определены в одном месте (Permissions enum)

## Пример: дополнительные разрешения

Пользователь `special_user` имеет роль `user` (только read разрешения), но ему выдано дополнительное разрешение `write:reports`. Таким образом он может:
- ✅ Читать пользователей (из роли user)
- ✅ Читать отчеты (из роли user)
- ✅ Писать отчеты (дополнительное разрешение)
- ❌ Писать пользователей (нет разрешения)
- ❌ Удалять пользователей (нет разрешения)
- ❌ Доступ к admin (нет разрешения)

## Тестирование

Запустите сервер:
```bash
uvicorn main:app --reload
```

Используйте файл `test_api.http` для тестирования всех сценариев (32 теста).

## Миграция с предыдущей версии

1. Определите все разрешения в `Permissions` enum
2. Создайте `ROLES_REGISTRY` с маппингом ролей на разрешения
3. Обновите `User` модель (добавьте `permissions` и `extra_permissions`)
4. Измените `PermissionChecker` для проверки разрешений
5. Обновите все эндпоинты для использования разрешений вместо ролей
