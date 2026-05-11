# Examples

이 문서는 에이전트 작업 원칙의 좋은/나쁜 예시를 모아둔 참고 자료다.

---

## 1. Think Before Coding

### Example 1: Hidden Assumptions

**User Request:** "Add a feature to export user data"

**❌ What LLMs Do (Wrong Assumptions)**

```python
def export_users(format='json'):
    """Export all users to a file."""
    users = User.query.all()

    if format == 'json':
        with open('users.json', 'w') as f:
            json.dump([u.to_dict() for u in users], f)
    elif format == 'csv':
        with open('users.csv', 'w') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'email', 'name'])
            writer.writeheader()
            writer.writerows([u.to_dict() for u in users])

    return f"Exported {len(users)} users"
```

**Problems:**
- Assumed it should export ALL users
- Assumed file location without asking
- Assumed which fields to include
- Assumed CSV fieldnames without checking actual data structure

**✅ What Should Happen (Surface Assumptions)**

```text
Before implementing, I need to clarify:

1. Scope: Export all users or filtered subset?
2. Format: Download file, background job, or API endpoint?
3. Fields: Which user fields are allowed?
4. Volume: How many users typically?

Simplest approach: Add an API endpoint that returns paginated JSON.
What's your preference?
```

### Example 2: Multiple Interpretations

**User Request:** "Make the search faster"

**❌ What LLMs Do (Pick Silently)**

```python
@lru_cache(maxsize=1000)
async def search(query: str) -> list[Result]:
    # ... 200 lines of optimization code
    ...
```

**✅ What Should Happen**

```text
"Make the search faster" could mean:

1. Faster response time
2. More concurrent searches
3. Faster perceived UX

Current search takes ~500ms for typical queries.
Which aspect matters most?
```

---

## 2. Simplicity First

### Example 1: Over-abstraction

**User Request:** "Add a function to calculate discount"

**❌ What LLMs Do (Overengineered)**

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

class DiscountStrategy(ABC):
    @abstractmethod
    def calculate(self, amount: float) -> float:
        pass

class PercentageDiscount(DiscountStrategy):
    def __init__(self, percentage: float):
        self.percentage = percentage

    def calculate(self, amount: float) -> float:
        return amount * (self.percentage / 100)

@dataclass
class DiscountConfig:
    strategy: DiscountStrategy
    min_purchase: float = 0.0

class DiscountCalculator:
    def __init__(self, config: DiscountConfig):
        self.config = config

    def apply_discount(self, amount: float) -> float:
        if amount < self.config.min_purchase:
            return 0
        return self.config.strategy.calculate(amount)
```

**✅ What Should Happen (Simple)**

```python
def calculate_discount(amount: float, percent: float) -> float:
    return amount * (percent / 100)
```

### Example 2: Speculative Features

**User Request:** "Save user preferences to database"

**❌ What LLMs Do (Unnecessary Features)**

```python
class PreferenceManager:
    def __init__(self, db, cache=None, validator=None):
        self.db = db
        self.cache = cache or InMemoryCache()
        self.validator = validator or DefaultValidator()

    def save(self, user_id: int, prefs: dict, merge: bool = True, notify: bool = False) -> bool:
        ...
```

**✅ What Should Happen (Just What Was Asked)**

```python
def save_preferences(db, user_id: int, preferences: dict):
    db.execute(
        "UPDATE users SET preferences = ? WHERE id = ?",
        (json.dumps(preferences), user_id)
    )
```

---

## 3. Surgical Changes

### Example 1: Drive-by Refactoring

**User Request:** "Fix the bug where empty emails crash the validator"

**❌ What LLMs Do (Too Much)**

```diff
 def validate_user(user_data):
-    if not user_data.get('email'):
+    email = user_data.get('email', '').strip()
+    if not email:
         raise ValueError("Email required")
+    if '@' not in email or '.' not in email.split('@')[1]:
+        raise ValueError("Invalid email")
+    username = user_data.get('username', '').strip()
+    if len(username) < 3:
+        raise ValueError("Username too short")
```

**✅ What Should Happen (Surgical)**

```diff
 def validate_user(user_data):
-    if not user_data.get('email'):
+    email = user_data.get('email', '')
+    if not email or not email.strip():
         raise ValueError("Email required")

-    if '@' not in user_data['email']:
+    if '@' not in email:
         raise ValueError("Invalid email")
```

### Example 2: Style Drift

**User Request:** "Add logging to the upload function"

**❌ What LLMs Do (Reformat Everything)**

```diff
-def upload_file(file_path, destination):
+def upload_file(file_path: str, destination: str) -> bool:
+    """Upload file to destination with logging."""
     try:
-        with open(file_path, 'rb') as f:
+        with open(file_path, "rb") as f:
             data = f.read()
```

**✅ What Should Happen (Match Existing Style)**

```diff
+import logging
+logger = logging.getLogger(__name__)

 def upload_file(file_path, destination):
+    logger.info(f'Starting upload: {file_path}')
     try:
         with open(file_path, 'rb') as f:
             data = f.read()
```

---

## 4. Goal-Driven Execution

### Example 1: Vague vs. Verifiable

**User Request:** "Fix the authentication system"

**❌ What LLMs Do (Vague Approach)**

```text
I'll fix the authentication system by:
1. Reviewing the code
2. Identifying issues
3. Making improvements
4. Testing the changes
```

**✅ What Should Happen (Verifiable Goals)**

```text
To "fix authentication," I need to define success criteria.

Plan:
1. Write test: Change password → old session invalidated
   Verify: Test fails
2. Implement invalidation
   Verify: Test passes
3. Check edge cases
   Verify: Additional tests pass
4. Verify no regression
   Verify: Full test suite green
```

### Example 2: Multi-Step with Verification

**User Request:** "Add rate limiting to the API"

**❌ What LLMs Do (All at Once)**

```python
# Implements full rate limiting with Redis, multiple strategies,
# configuration system, and monitoring in one large commit
```

**✅ What Should Happen (Incremental with Verification)**

```text
1. Add basic in-memory rate limiting
   Verify: 10 succeed, the rest return 429
2. Extract to middleware
   Verify: Existing endpoint tests still pass
3. Add Redis backend
   Verify: Rate limit survives restart and multiple instances
```

### Example 3: Test-First Verification

**User Request:** "The sorting breaks when there are duplicate scores"

**❌ What LLMs Do (Fix Without Reproducing)**

```python
def sort_scores(scores):
    return sorted(scores, key=lambda x: (-x['score'], x['name']))
```

**✅ What Should Happen (Reproduce First)**

```python
def test_sort_with_duplicate_scores():
    scores = [
        {'name': 'Alice', 'score': 100},
        {'name': 'Bob', 'score': 100},
        {'name': 'Charlie', 'score': 90},
    ]

    result = sort_scores(scores)

    assert result[0]['score'] == 100
    assert result[1]['score'] == 100
    assert result[2]['score'] == 90
```

---

## Anti-Patterns Summary

| Principle | Anti-Pattern | Fix |
|-----------|-------------|-----|
| Think Before Coding | Silently assumes format, fields, scope | List assumptions explicitly and ask |
| Simplicity First | Strategy pattern for one simple function | Keep one function until complexity is needed |
| Surgical Changes | Reformats, adds type hints while fixing a bug | Only change lines tied to the request |
| Goal-Driven | "I'll review and improve it" | Define a testable success criterion first |

## Key Insight

The "overcomplicated" examples are not obviously broken. The problem is timing: they introduce complexity before it is needed.

Good code solves today's problem simply. Tomorrow's problem can be handled when it actually arrives.
