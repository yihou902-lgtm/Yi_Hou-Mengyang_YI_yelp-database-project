# Yelp 商家类别表生成说明 / Business Category Setup

## 1. 项目用途

使用 Yelp 官方类别词表 `yelp_official_categories.csv`，从 MySQL 数据库 `yelp_project` 中的 `business.categories` 字段提取商家类别，建立 `business_category`（每行对应一组 `business_id` + `category`）。

**重要：** 某些类别名称本身含有逗号（如 `Wills, Trusts, & Probates`），不能简单地用逗号拆分。脚本会优先匹配官方词表中的完整类别名称。对官方词表中缺失的历史标签，脚本会保留并记录在审核 CSV 中；这些标签并不等于已通过官方词表验证。

## 2. 需要的文件

将以下两个文件放在**同一文件夹**：

```text
project/
├── build_business_category_from_csv.py
└── yelp_official_categories.csv
```

运行后还会自动生成 `business_category_unverified.csv`，用于审核未被官方词表识别的类别。

## 3. 运行前提

- 已安装 Python 3 和 MySQL 8。
- 本机 MySQL 正在运行，且可使用 `root` 账号和密码连接 `localhost`。
- MySQL 中已创建数据库 `yelp_project`，并已导入原始 `business` 表。
- `business` 至少有 `business_id`、`categories` 两列；本脚本的外键要求 `business.business_id` 与示例项目一致：`VARCHAR(32)`、字符集 `utf8mb4`、排序规则 `utf8mb4_0900_ai_ci`。
- MySQL 账号需要建表、删临时表、插入、查询和重命名表等权限。
- 不需要 Yelp API Key，也不需要创建 Python 虚拟环境。

> 如果你的数据库名、账号、服务器或字段定义不同，需要先修改 Python 脚本中的连接配置和建表 SQL；不要直接照搬执行。

## 4. 运行步骤

在 Mac Terminal 或 Windows Terminal 中进入保存上述两个文件的文件夹，然后安装依赖并运行：

```bash
python3 -m pip install mysql-connector-python
python3 build_business_category_from_csv.py
```

Windows 上如果没有 `python3` 命令，可以改用 `py` 或 `python`：

```powershell
py -m pip install mysql-connector-python
py build_business_category_from_csv.py
```

出现 `MySQL root password:` 时输入**本机 MySQL 的 root 密码**（输入时不显示字符，属于正常现象）。不要将密码提交到 GitHub。

## 5. 运行结果与检查

脚本会先生成临时表 `business_category_csv_staging`，其字段为：

| 字段 | 含义 |
| --- | --- |
| `business_id` | 商家 ID，关联 `business.business_id` |
| `category` | 一个完整的商家类别名称 |

在 MySQL Workbench 执行：

```sql
USE yelp_project;

SELECT COUNT(*) AS total_rows
FROM business_category_csv_staging;

SELECT category, COUNT(*) AS business_count
FROM business_category_csv_staging
GROUP BY category
ORDER BY business_count DESC
LIMIT 20;

SELECT * FROM business_category_csv_staging LIMIT 20;
```

在我们使用的 Yelp 数据集上，运行结果是 **150,346 家商家、663,357 条类别关联**；官方词表无法验证 **11 个历史类别名称、4,418 次类别关联**。这是本次数据的参考值，队友如果使用不同版本的数据，结果可能不同。

脚本会将未验证记录写入 `business_category_unverified.csv`。**只要存在未验证类别，脚本就会安全停止在 staging 阶段，不会自动替换正式表。** 本项目已经决定保留这 11 个历史类别；其他数据集请先检查审核文件再决定。

## 6. 审核后生成正式 `business_category` 表

**仅在确认 staging 数据正确、决定保留未验证的历史标签后执行。**

### 情况 A：数据库里还没有 `business_category`

```sql
USE yelp_project;
RENAME TABLE business_category_csv_staging TO business_category;
```

### 情况 B：数据库里已经有 `business_category`

先确认 `business_category_backup` **不存在**，且没有其他表通过外键引用旧的 `business_category`，再执行：

```sql
USE yelp_project;

RENAME TABLE
    business_category TO business_category_backup,
    business_category_csv_staging TO business_category;
```

这会把旧表保存在 `business_category_backup`。如果已有同名备份，**不要覆盖或删除它**，应另选备份名称。

> 注意：此处的备份名是 `business_category_backup`。Python 脚本在“没有未验证类别、自动替换”这一不同分支使用的备份名是 `business_category_before_csv_backup`；不要混淆。

## 7. 最终验证

```sql
USE yelp_project;

SHOW TABLES LIKE 'business_category%';

SELECT COUNT(*) AS total_rows FROM business_category;

SELECT b.name, bc.category
FROM business AS b
JOIN business_category AS bc ON b.business_id = bc.business_id
LIMIT 20;
```

本次数据的正式表应有 **663,357** 行。`business` 原始表不被修改。

## 8. 常见问题

- **`ModuleNotFoundError: No module named 'mysql'`**：在运行脚本的同一个 Python 环境中执行 `python3 -m pip install mysql-connector-python`。
- **`Access denied for user 'root'`**：检查本机 MySQL root 密码和连接权限。
- **`Unknown database 'yelp_project'`**：先创建数据库并导入 `business` 表，或修改脚本中的 `DB`。
- **`Cannot add foreign key constraint` / 错误 3780**：核对 `business.business_id` 的类型、字符集和排序规则是否与脚本的 staging 表一致。
- **找不到 CSV**：确保 `yelp_official_categories.csv` 与 `.py` 文件在同一文件夹。
- **出现 `SAFETY STOP`**：这是预期的保护行为。检查 `business_category_unverified.csv` 后，按第 6 节手动启用 staging 表。
- **再次运行脚本**：脚本会删除并重建 `business_category_csv_staging`，因此不要在该表中保存需要保留的手动修改；已完成的正式表不会因为发现未验证类别而被自动替换。

## 9. GitHub 共享建议

上传 `.py`、官方类别 `.csv` 和本说明文件；**不要上传** MySQL 密码、`yelp_env/` 虚拟环境、数据库数据目录或未经许可共享的原始数据集。队友需要自行导入原始 `business` 数据后才能运行脚本。
