# 数据库快照与完整性校验

为 SQLite 小型应用生成独立备份。源库采用只读连接，先在临时目录完成在线备份和完整性检查，再把数据库与校验清单一起移入独立目录。每次使用新目录，保留旧快照。

```bash
python snapshot.py create app.db backups
python snapshot.py verify backups/快照编号
python -m unittest test_snapshot
```

将第一条命令中的 `app.db` 换成已有数据库。第二条命令的目录使用第一条输出的完整路径。验证成功返回 0，失败返回 2。

清单保存文件长度、表数量和 SHA-256 摘要。复核时比对摘要和表数量，并重新执行数据库完整性检查。清单与副本放在一起只能帮助发现意外损坏。请将备份目录置于仓库外，并单独安排异地保存和恢复演练。

## 运行环境与来源

新增脚本使用 Python 3.11 或更高版本。基于 [dunnesquared/sqlite3backup](https://github.com/dunnesquared/sqlite3backup/tree/690fbb3a41965794f76eebcd4d91d5f2c1d89686) 二次开发，保留[原项目说明](README.upstream.md)、[许可证](LICENSE)和提交历史。
