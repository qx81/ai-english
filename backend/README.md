# AI Sentence Learner 启动说明

这是一个前后端分离的英语句子练习项目：

- 前端：Vue 3 + Vite
- 后端：FastAPI + SQLAlchemy
- 数据库：MySQL
- AI 生成：兼容 OpenAI `/chat/completions` 格式的接口

## 目录结构

```text
AI Sentence Learner/
├─ .env                  # 前端环境变量
├─ package.json          # 前端依赖与脚本
├─ src/                  # 前端代码
└─ backend/
   ├─ .env               # 后端环境变量
   ├─ main.py            # FastAPI 入口
   ├─ seed.py            # 初始化基础数据
   ├─ import_words.py    # 导入词库 CSV
   └─ requirements.txt   # 后端依赖
```

## 1. 准备 MySQL

先确认 MySQL 已启动，并创建数据库：

```sql
CREATE DATABASE IF NOT EXISTS ai_sentence_learner DEFAULT CHARACTER SET utf8mb4;
```

如果你不确定账号密码是否正确，可以先测试：

```bash
mysql -u root -p
```

## 2. 配置环境变量

### 前端 `.env`

项目根目录的 `.env` 用来告诉前端后端地址：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 后端 `backend/.env`

后端目录下的 `.env` 用来配置数据库和 AI 接口：

```env
DATABASE_URL=mysql+pymysql://root:你的MySQL密码@127.0.0.1:3306/ai_sentence_learner
AI_API_KEY=你的AI接口密钥
AI_BASE_URL=https://你的AI服务地址/v1
AI_MODEL=你的模型名称
```

注意：

- `DATABASE_URL` 里的用户名、密码、端口、数据库名必须和你的 MySQL 一致。
- 如果 MySQL root 没有密码，可以写成：

```env
DATABASE_URL=mysql+pymysql://root@127.0.0.1:3306/ai_sentence_learner
```

- 如果密码包含 `@`、`#`、`:`、`/` 等特殊字符，需要做 URL 编码。
- `AI_BASE_URL` 需要兼容 OpenAI 接口格式，并提供 `/chat/completions` 接口。
- 如果 AI 接口失败，后端会自动使用本地测试句子兜底。

## 3. 安装后端依赖

进入后端目录：

```bash
cd backend
pip install -r requirements.txt
```

## 4. 初始化后端数据

在 `backend` 目录执行：

```bash
python seed.py
```

这个命令会创建数据表，并写入基础场景和默认词库。

如果遇到：

```text
Access denied for user 'root'@'localhost'
```

说明 `backend/.env` 里的 MySQL 用户名或密码不正确。

## 5. 导入词库 CSV

导入 IELTS：

```bash
python import_words.py --file "D:\codex\mimo-vocab-generator\outputs\ielts_words.csv" --book IELTS --level IELTS
```

导入 CET6：

```bash
python import_words.py --file "D:\codex\mimo-vocab-generator\outputs\cet6_words.csv" --book CET6 --level CET6
```

CSV 支持两种格式。

有表头：

```csv
word,meaning,difficulty,example
reserve,预订,2,I would like to reserve a room.
```

无表头：

```csv
reserve,预订,2,I would like to reserve a room.
```

字段顺序为：

```text
word,meaning,difficulty,example
```

重复导入同一个单词时，会更新释义、难度和例句，不会插入重复单词。

## 6. 启动后端服务

在 `backend` 目录执行：

```bash
uvicorn main:app --reload
```

后端默认地址：

```text
http://127.0.0.1:8000
```

可以打开或请求健康检查接口：

```bash
curl http://127.0.0.1:8000/health
```

正常返回：

```json
{"status":"ok"}
```

## 7. 安装前端依赖

打开新的终端，回到项目根目录：

```bash
cd "D:\codex\AI Sentence Learner"
npm install
```

如果已经安装过依赖，可以跳过这一步。

## 8. 启动前端服务

在项目根目录执行：

```bash
npm run dev
```

Vite 默认会启动在：

```text
http://127.0.0.1:5173
```

如果 `5173` 被占用，Vite 会自动换成 `5174` 或其他端口，请以终端输出为准。

## 9. 浏览器访问

打开前端地址，例如：

```text
http://127.0.0.1:5173
```

或：

```text
http://127.0.0.1:5174
```

启动顺序建议：

1. 启动 MySQL
2. 启动后端 `uvicorn main:app --reload`
3. 启动前端 `npm run dev`
4. 打开浏览器访问前端页面

## 10. 常见问题

### 页面显示“后端服务未连接”

先确认后端是否正常：

```bash
curl http://127.0.0.1:8000/health
```

如果健康检查失败，说明后端没有启动或启动报错。

如果健康检查正常，但前端仍提示未连接，通常是 CORS 端口没有放行。当前后端默认允许：

```text
http://localhost:5173
http://127.0.0.1:5173
http://localhost:5174
http://127.0.0.1:5174
```

如果 Vite 启动到了其他端口，需要在 `backend/config.py` 的 `cors_origins` 中加上对应地址，然后重启后端。

### `python seed.py` 连接数据库失败

检查 `backend/.env`：

```env
DATABASE_URL=mysql+pymysql://root:你的MySQL密码@127.0.0.1:3306/ai_sentence_learner
```

再确认数据库已创建：

```sql
CREATE DATABASE IF NOT EXISTS ai_sentence_learner DEFAULT CHARACTER SET utf8mb4;
```

### 生成句子不是 AI 返回的

后端在以下情况下会切换到本地测试句子：

- `AI_API_KEY` 为空
- `AI_BASE_URL` 不可访问
- 模型接口超时
- 返回内容不是可解析的 JSON

检查 `backend/.env` 里的：

```env
AI_API_KEY=
AI_BASE_URL=
AI_MODEL=
```

## 11. 快速测试接口

场景列表：

```bash
curl http://127.0.0.1:8000/api/scenes
```

词库列表：

```bash
curl http://127.0.0.1:8000/api/word-books
```

生成练习句子：

```bash
curl -X POST http://127.0.0.1:8000/api/practice/generate ^
  -H "Content-Type: application/json" ^
  -d "{\"scene_id\":1,\"word_book_id\":1}"
```
