# Edge Case Analysis - Task API

## Critical Vulnerabilities Found

### 1. File System Issues
- ❌ **Missing data directory** - App crashes if `data/` folder deleted
- ❌ **Corrupted JSON file** - No recovery from malformed JSON
- ❌ **Disk full** - Write operations fail silently
- ❌ **Permission errors** - No handling for read/write permission issues
- ❌ **Concurrent file access** - Race conditions on simultaneous writes

### 2. Input Validation Issues
- ❌ **Empty/whitespace titles** - Accepted but creates useless tasks
- ❌ **Extremely long titles** - No length limits (DoS vector)
- ❌ **Extremely long tag lists** - No limit on number of tags
- ❌ **Special characters** - No sanitization of input
- ❌ **Unicode/emoji handling** - Potential JSON encoding issues
- ❌ **Null/None values** - Not properly validated

### 3. Data Integrity Issues
- ❌ **ID conflicts** - Simple increment can cause duplicates after deletions
- ❌ **Missing required fields** - Old data might lack new fields
- ❌ **Type mismatches** - No validation of data types in storage

### 4. API Layer Issues
- ❌ **Content-Type not validated** - Accepts non-JSON content types
- ❌ **Request size limits** - No max body size (memory exhaustion)
- ❌ **Missing error handlers** - Generic 500 errors expose internals
- ❌ **No request timeouts** - Long-running operations can hang

### 5. Database Layer Issues
- ❌ **No transaction support** - Partial writes can corrupt data
- ❌ **No backup/rollback** - Failed writes destroy data
- ❌ **No integrity checks** - Corrupted data loaded without validation

### 6. Resource Exhaustion
- ❌ **Memory limits** - Large JSON files loaded entirely into memory
- ❌ **No pagination** - GET /tasks can return unlimited data
- ❌ **No rate limiting** - API can be hammered with requests

## Crash Scenarios by Severity

### CRITICAL (App Crashes)
1. Corrupted JSON file → JSONDecodeError
2. Missing data directory → FileNotFoundError
3. Disk full during write → OSError
4. Permission denied → PermissionError
5. Invalid UTF-8 in file → UnicodeDecodeError

### HIGH (Data Loss)
6. Concurrent writes → Race condition, lost data
7. Power loss during write → Corrupted file
8. Failed validation after write → Inconsistent state

### MEDIUM (Poor UX)
9. Empty titles accepted → Unusable tasks
10. Extremely long inputs → Performance degradation
11. Generic error messages → Poor debugging

### LOW (Edge Cases)
12. Special characters in tags → Display issues
13. ID integer overflow → Unlikely but possible
14. Timezone issues in logger → Wrong timestamps
