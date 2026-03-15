# Kaishek 凯申物流

基于 MySQL + FastAPI 的物流网点、货物等级与库存管理（阶段一+二）。

## 环境要求

- Python 3.10+
- MySQL 8.x（需先创建数据库，如 `kaishek_logistics`）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置数据库

复制 `.env.example` 为 `.env`，修改 `DATABASE_URL` 为你的 MySQL 连接信息：

```
DATABASE_URL=mysql+pymysql://用户:密码@localhost:3306/kaishek_logistics
```

### 3. 初始化表结构

在项目根目录执行（会创建 `outlets`、`goods_tiers`、`inventory`、`inventory_log` 表）：

```bash
python -m scripts.init_db
```

### 4. 填充测试假数据（可选）

插入 6 个网点、5 档货物等级及部分网点初始库存，便于本地测试与联调：

```bash
python -m scripts.seed_fake_data
```

若表内已有数据会跳过；加 `--force` 可清空后重新插入（慎用）。

### 5. 启动服务

```bash
python main.py
```

或：

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问：

- API 文档：<http://localhost:8000/docs>
- 网点接口：`/outlets`（列表、详情、创建、更新、删除）
- 货物等级接口：`/goods-tiers`（列表、详情、创建、更新、删除）
- 库存接口：`/inventory`（列表、按网点查、入库、出库）

## 测试假数据说明

执行 `python -m scripts.seed_fake_data` 后会得到：

- **货物等级**：5 档（5/10/15/20/25 kg），编码 T5～T25，单价 10/22/35/48/60 元
- **网点**：6 个（北京、上海、广州、深圳、杭州、成都），编码 KS-BJ-01、KS-SH-01 等，含地址与电话
- **库存**：北京(1)、上海(2)、广州(3) 等网点部分等级有初始数量，便于测试出库与按网点查询

数据设计满足业务关联，便于后续做运输、销售等接口测试。

## 货物等级说明

货物按重量分为 5 档：**5kg、10kg、15kg、20kg、25kg**。同等级货物单价一致，通过「货物等级」接口维护。

## 分阶段说明

详见 [docs/实施建议-分阶段开发.md](docs/实施建议-分阶段开发.md)。当前已完成阶段一（基础数据）与阶段二（库存与货物流动）。

## 问题与修复记录

遇到数据库连接失败、/docs 空白、404 等问题时，可查看 [docs/问题与修复记录.md](docs/问题与修复记录.md)，其中记录了常见问题与对应修复方法。
