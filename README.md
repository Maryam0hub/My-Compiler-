# Mini Language Compiler

A complete compiler implementation for a simple programming language called **Mini**, built in Python.

---

## 📚 Course Information

| Field | Details |
|-------|---------|
| **Course** | Compiler Construction |
| **Code** | COSC-3104 |
| **Instructor** | Miss Iffat Razzaq |
| **Department** | Computer Science |
| **Semester** | 7th |

---

## 📁 Project Structure

mini-compiler/
│
├── lexer.py # Phase 1: Lexical Analyzer
├── parser.py # Phase 2: Syntax Analyzer (Parser)
├── semantic.py # Phase 3: Semantic Analyzer
├── ir.py # Phase 4: Intermediate Representation
├── codegen.py # Phase 5: Code Generator
├── compiler.py # Main Compiler Driver
├── test.mini # Sample Test Program
└── README.md # Project Documentation


---

## 🔄 Compiler Pipeline / Flow

┌─────────────────────────────────────────────────────────────────┐
│ SOURCE CODE │
│ (test.mini) │
└─────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 1: LEXICAL ANALYSIS (lexer.py) │
│ ───────────────────────────────────── │
│ • Reads source code character by character │
│ • Identifies tokens (keywords, identifiers, operators) │
│ • Removes whitespace and comments │
│ • Output: Token Stream │
└─────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 2: SYNTAX ANALYSIS (parser.py) │
│ ───────────────────────────────────── │
│ • Parses token stream using grammar rules │
│ • Builds Abstract Syntax Tree (AST) │
│ • Detects syntax errors │
│ • Output: AST │
└─────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 3: SEMANTIC ANALYSIS (semantic.py) │
│ ───────────────────────────────────────── │
│ • Builds Symbol Table │
│ • Type checking │
│ • Scope validation │
│ • Detects semantic errors │
│ • Output: Annotated AST + Symbol Table │
└─────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 4: INTERMEDIATE REPRESENTATION (ir.py) │
│ ──────────────────────────────────────────── │
│ • Generates Three-Address Code (TAC) │
│ • Creates IR Instructions │
│ • Builds Control Flow Graph (CFG) │
│ • Output: IR + TAC + CFG │
└─────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 5: CODE GENERATION (codegen.py) │
│ ────────────────────────────────────── │
│ • Generates target code (Python) │
│ • Translates IR to executable code │
│ • Output: Executable Python Code │
└─────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 6: EXECUTION │
│ ────────────────── │
│ • Executes generated Python code │
│ • Displays program output │
└─────────────────────────────────────────────────────────────────┘


---

## 🛠️ Compiler Components

### 1. Lexer (Lexical Analyzer)
**File:** `lexer.py`

| Component | Description |
|-----------|-------------|
| **Input** | Source code string |
| **Output** | List of tokens |
| **Function** | Tokenization |

**Tokens Recognized:**
- Keywords: `var`, `print`, `if`, `else`, `while`
- Operators: `+`, `-`, `*`, `/`, `=`, `==`, `!=`, `<`, `>`, `<=`, `>=`
- Delimiters: `(`, `)`, `{`, `}`, `;`
- Literals: Integer numbers
- Identifiers: Variable names

---

### 2. Parser (Syntax Analyzer)
**File:** `parser.py`

| Component | Description |
|-----------|-------------|
| **Input** | Token stream |
| **Output** | Abstract Syntax Tree (AST) |
| **Method** | Recursive Descent Parsing |

**Grammar Rules:**

program → statement*
statement → varDecl | assignment | printStmt | ifStmt | whileStmt
varDecl → "var" IDENTIFIER "=" expression ";"
assignment → IDENTIFIER "=" expression ";"
printStmt → "print" "(" expression ")" ";"
ifStmt → "if" "(" expression ")" block ("else" block)?
whileStmt → "while" "(" expression ")" block
block → "{" statement* "}"
expression → comparison
comparison → additive (("==" | "!=" | "<" | ">" | "<=" | ">=") additive)*
additive → multiplicative (("+" | "-") multiplicative)*
multiplicative → primary (("" | "/") primary)
primary → NUMBER | IDENTIFIER | "(" expression ")"


---

### 3. Semantic Analyzer
**File:** `semantic.py`

| Component | Description |
|-----------|-------------|
| **Input** | AST |
| **Output** | Annotated AST + Symbol Table |
| **Function** | Type checking, scope validation |

**Checks Performed:**
- Variable declaration before use
- Duplicate variable declarations
- Type compatibility in operations

---

### 4. Intermediate Representation (IR)
**File:** `ir.py`

| Component | Description |
|-----------|-------------|
| **Input** | AST |
| **Output** | IR Instructions, TAC, CFG |
| **Function** | Platform-independent code representation |

**IR Components:**
- **Three-Address Code (TAC):** `t1 = a + b`
- **Control Flow Graph (CFG):** Basic blocks and edges
- **IR Instructions:** Load, Store, Arithmetic, Jump, etc.

---

### 5. Code Generator
**File:** `codegen.py`

| Component | Description |
|-----------|-------------|
| **Input** | AST / IR |
| **Output** | Python code |
| **Function** | Target code generation |

---

## 🚀 How to Run

### Prerequisites
- Python 3.7 or higher

### Step 1: Clone or Create Project
```bash
mkdir mini-compiler
cd mini-compiler

Step 2: Create all files
Copy all source files into the directory.

Step 3: Run the Compiler

python compiler.py test.mini
