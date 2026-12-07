# 王立人 · 学术主页（GitHub Pages）

本仓库生成个人学术主页，发布后地址：<https://lirenster.github.io>

## 目录结构

```
homepage/
├── input/                 ← 只读资料包，改网站内容只改这里
│   ├── bio.md             姓名 / 职称 / 单位 / 邮箱 + 中英文简介
│   ├── publications.md    论文列表（真实 DOI、共同一作/通讯标记；- rep: yes 表示代表作）
│   ├── courses_tools.md   工具与资源（ContactSeek / haA3A-CBE / evoCas12f）
│   └── avatar.jpg         头像（1:1，裁剪自证件照）
├── build.py               零依赖生成器：input/ → index.html + assets/avatar.jpg
├── index.html             生成的站点（提交到仓库，GitHub Pages 直接托管）
└── assets/avatar.jpg      生成的头像副本
```

## 修改内容

1. 编辑 `input/` 里的 md 文件（bio / publications / courses_tools），换头像就覆盖 `input/avatar.jpg`
2. 重新生成站点：

   ```bash
   cd /Users/lirenster/Document/Liren/homepage
   python3 build.py
   ```

3. 本地预览（可选）：

   ```bash
   python3 -m http.server 8000
   # 浏览器打开 http://127.0.0.1:8000
   ```

## 同步到网站

对 Agent 说：**“请帮我 commit 当前改动并 push 到 github”**

Agent 会执行：`python3 build.py` → `git add -A` → `git commit` → `git push`。

## 环境记录（首次配置）

- 仓库：`git@github.com:lirenster/lirenster.github.io.git`（main 分支）
- SSH 私钥：`~/.ssh/id_ed25519_github`（公钥已添加到 GitHub 账户）
- git 身份（仅本仓库）：`Liren Wang <lrwang@bio.ecnu.edu.cn>`
- 发布方式：GitHub Pages → Source = main 分支根目录，无需 Actions
