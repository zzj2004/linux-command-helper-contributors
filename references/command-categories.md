# Linux 命令分类体系

本 Skill 将常用 Linux 命令分为 10 个类别，方便用户按类学习和查找。

## 分类总览

| 分类标识 | 中文名称 | 说明 |
|---------|---------|------|
| file | 文件操作 | 文件的创建、复制、移动、删除、查找等 |
| directory | 目录操作 | 目录的创建、切换、查看等 |
| text | 文本处理 | 文件内容查看、搜索、编辑、统计等 |
| system | 系统管理 | 系统信息、服务管理、环境变量、定时任务等 |
| network | 网络操作 | 网络测试、文件传输、远程登录等 |
| permission | 权限管理 | 文件权限和所有者的修改 |
| process | 进程管理 | 查看、监控、终止进程 |
| package | 软件包管理 | 软件的安装、卸载、更新 |
| disk | 磁盘管理 | 磁盘空间和文件大小查看 |
| archive | 压缩解压 | 文件的打包、压缩和解压 |

## 各分类核心命令速查

### file（文件操作）
- `ls` — 列出文件
- `cp` — 复制文件
- `mv` — 移动/重命名
- `rm` — 删除文件
- `touch` — 创建空文件
- `find` — 搜索文件
- `ln` — 创建链接

### directory（目录操作）
- `cd` — 切换目录
- `pwd` — 显示当前路径
- `mkdir` — 创建目录

### text（文本处理）
- `cat` — 查看文件内容
- `less` — 分页查看
- `head` — 查看开头
- `tail` — 查看末尾
- `grep` — 搜索内容
- `wc` — 统计行数/字数
- `sort` — 排序
- `uniq` — 去重
- `sed` — 文本替换
- `awk` — 列处理
- `echo` — 输出文本
- `xargs` — 批量处理

### system（系统管理）
- `uname` — 系统信息
- `hostname` — 主机名
- `whoami` — 当前用户
- `date` — 日期时间
- `free` — 内存使用
- `history` — 命令历史
- `man` — 帮助手册
- `systemctl` — 服务管理
- `crontab` — 定时任务
- `env` — 环境变量
- `clear` — 清屏

### network（网络操作）
- `ping` — 测试连通性
- `curl` — HTTP 请求/下载
- `wget` — 下载文件
- `ifconfig` / `ip addr` — 网络配置
- `ssh` — 远程登录
- `scp` — 远程复制

### permission（权限管理）
- `chmod` — 修改权限
- `chown` — 修改所有者

### process（进程管理）
- `ps` — 查看进程
- `top` — 实时监控
- `kill` — 终止进程

### package（软件包管理）
- `apt` — Debian/Ubuntu 包管理
- `yum` — CentOS/RHEL 包管理

### disk（磁盘管理）
- `df` — 磁盘空间
- `du` — 文件/目录大小

### archive（压缩解压）
- `tar` — 打包/解包
- `zip` / `unzip` — zip 压缩/解压
