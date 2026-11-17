# Yelp 数据库项目：user_friend 好友关系表建表说明

## 一、目的

将原始 `user` 表中以逗号分隔的 `friends` 字段拆分为独立的 `user_friend` 表，每行表示一条好友关系：

| user_id | friend_id |
| --- | --- |
| 用户 A | 用户 B |
| 用户 A | 用户 C |

- `(user_id, friend_id)` 是联合主键，避免重复的有向关系。
- `A → B` 与 `B → A` 视为两条不同记录，不会自动补全反向关系。
- 仅保留两端用户均存在于已导入 `user` 表中的关系；未匹配到的好友 ID 写入审计 CSV。

## 二、压缩包文件

- `build_user_friend.py`：Python 建表及数据拆分脚本。
- `verify_and_publish.sql`：验证数据、将临时表发布为正式表的 SQL。
- `README.md`：本中文说明。

**压缩包不包含 Yelp 原始数据或 MySQL 数据表导出文件。**

## 三、运行前准备

1. 安装并启动 MySQL 8.x。
2. 确保数据库 `yelp_project` 已建立，且已导入 `user` 表；该表至少需要 `user_id` 和 `friends` 字段，`user_id` 需有唯一索引或主键。
3. 安装 Python 3 和依赖：

   ```bash
   python3 -m pip install mysql-connector-python
   ```

4. 确保磁盘有足够空间（上千万条带索引的记录可能占用数 GB），电脑保持供电和唤醒状态。
5. 如果使用的数据库不叫 `yelp_project`，先修改 `build_user_friend.py` 开头的 `DB = 'yelp_project'`。

## 四、建表步骤

### 第 1 步：运行 Python

在终端进入解压后的文件夹，执行：

```bash
python3 build_user_friend.py
```

依次输入：
- `MySQL host [localhost]`：本机 MySQL 直接回车。
- `MySQL username [root]`：使用 root 可直接回车，否则输入自己的用户名。
- `MySQL password`：输入自己的 MySQL 密码。

### 第 2 步：等待脚本完成

脚本会：
1. 创建临时表 `user_friend_staging`（**不会直接改动正式表 `user_friend`**）。
2. 逐批读取 `user.friends`，拆分好友 ID。
3. 检查好友 ID 是否在 `user` 表中，过滤无效/重复关系。
4. 插入有效好友关系。
5. 生成 `user_friend_missing_ids.csv`，记录无法匹配的好友关系，供数据清洗审计。
6. 在终端打印处理用户数、解析条目数、有效关系数。

处理可能需要较长时间。运行过程中不要关闭终端、让电脑睡眠或重复启动脚本。

### 第 3 步：检查临时表

在 MySQL Workbench 执行：

```sql
USE yelp_project;

SELECT COUNT(*) AS total
FROM user_friend_staging;

SELECT *
FROM user_friend_staging
LIMIT 10;

SHOW TABLES LIKE 'user_friend';
```

确认数量、样例合理，并检查 `user_friend_missing_ids.csv`。

### 第 4 步：改为正式表

**只有当 `SHOW TABLES LIKE 'user_friend'` 没有返回结果时，才执行：**

```sql
RENAME TABLE user_friend_staging TO user_friend;
```

如果 `user_friend` 已存在，先检查，不要覆盖。

### 第 5 步：最终验证

```sql
SELECT COUNT(*) AS total_friendships
FROM yelp_project.user_friend;
```

## 五、我们这份数据的实际结果

| 指标 | 数量 |
| --- | ---: |
| 扫描用户数 | 1,987,897 |
| 解析好友条目数 | 105,225,474 |
| 有效且不重复的好友关系数 | **14,611,748** |

注意：解析好友条目数不等于最终插入记录数；差异可能包括未匹配的好友 ID 和去重等因素。不同版本或导入范围的数据，统计结果可能不同。

## 六、注意事项

- 若 `user_friend_staging` 已存在，脚本会停止以防覆盖；请先判断它是完整结果还是上次中断遗留，**不要直接删除**。
- 如果正式表 `user_friend` 已存在，不要重新执行重命名。
- 请勿将数据库密码提交到 GitHub。
- 审计 CSV 及 Yelp 原始数据是否能共享，需要遵守数据集的使用和共享规定。
- 如果队友直接使用同一个已建好的 MySQL 数据库，就不必重复运行此脚本。
