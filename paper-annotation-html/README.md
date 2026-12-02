# paper-annotation-html

把一篇英文学术论文转成**单个自包含的 HTML 精读批注**：左栏英中对照（五色论证高亮 + 中文意译），右栏逐段批注，图表 base64 内嵌，底部论证结构总览。双击即可离线打开，无需构建、无需联网。

## 产出样例

- 单个 `.html` 文件，图片内嵌，可直接转发
- 五色标注：黄=主张、红=术语、蓝=证据、绿=让步、紫=方法
- 每段一张批注卡：段落功能 / 逻辑角色 / 论证技巧或潜在漏洞
- 底部：逻辑骨架（问题→论点→证据→反驳→结论）+ 一句话主张 + 最强处/最弱处

## 安装

把整个文件夹放进你的 skills 目录，任选其一：

```bash
# 全局（所有项目可用）
~/.trae-cn/skills/paper-annotation-html/

# 项目级（仅当前仓库）
<project>/.trae/skills/paper-annotation-html/
```

目录结构保持不变即可被加载：

```
paper-annotation-html/
├── SKILL.md                  # 技能说明与工作流
├── assets/template.html      # 输出 HTML 版式模板（复制后替换内容）
└── scripts/extract_figures.py# PDF 图片裁切 + base64 内嵌
```

## 依赖

仅图片脚本需要 Python 与 PyMuPDF：

```bash
pip install pymupdf
```

## 使用

在对话中提出需求即可触发，例如：

- 「把这篇论文做成双语双栏批注 HTML」
- 「精读这篇 PDF，做文献批注」
- 「生成论文的双栏中英对照 HTML」

脚本单独使用：

```bash
# 提取 PDF 内嵌位图
python scripts/extract_figures.py paper.pdf figs --mode embedded

# 矢量图 / 多面板图：按页面区域渲染（坐标单位 pt，原点在页面左上角）
python scripts/extract_figures.py paper.pdf figs --mode region --page 2 --rect "36,40,558,318" --dpi 300 --base64
```

## 适用与不适用

- 适用：英文学术论文精读、组会汇报前的文献拆解、需要论证结构可视化的场景
- 不适用：单纯翻译、写摘要、综述写作（这类需求请直接用通用对话能力）
