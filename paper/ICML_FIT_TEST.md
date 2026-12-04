# ICML 2027 模板试排（LEAD_ROUND6 第 6.1 节；临时分支 `icml/fit-test`，不合并）

## 设置

- **基线**：`paper/composability` 51f10a3。
- **样式**：官方 `icml2027.zip`（`icml2027.sty` 注明 "version of 2027-10-30"）和示例论文，都下载自 icml.cc 的 2027 Author Instructions 页：
  - <https://media.icml.cc/Conferences/ICML2027/styles/icml2027.zip>
  - <https://media.icml.cc/Conferences/ICML2027/styles/example_paper.pdf>
- **改动**：
  - 导言换成 ICML 2027 的形式：去掉 geometry，`[numbers]{natbib}` 改为 icml2027 自带的 natbib，参考文献样式改为 `icml2027.bst`；
  - 标题块用 `\twocolumn[\icmltitle ...]`；
  - 匿名，双栏；
  - 附录前加 `\newpage\appendix\onecolumn`，附录仍放在参考文献之后；
  - 正文 6 个浮动体改为通栏（`figure*`/`table*`）。
- **没有改动**：任何措辞，以及任何内容。
- **编译**：tectonic，43 页，没有未定义的引用或文献。
  - tectonic 自动从自带资源包取了样式依赖的宏包（times、eso-pic、forloop、microtype 等），没有缺包，也没有用 pip 或 conda 安装任何东西。
- **overfull**：2 处，各 1.5pt，都在附录 removed 表的表头。

## 篇幅

- 正文从第 1 页到第 10 页：第 1–9 页写满，第 10 页左栏写满，右栏写到约四分之一处（结论末句在 y ≈ 556pt，栏顶 ≈ 720pt，栏高 650pt）。
- 合计约 **9.6 页**，比 8 页上限多约 **1.6 页**。
- 参考文献从第 10 页右栏开始。

## 浮动体（都是通栏，置顶；栏宽 234.9pt，通栏宽 487.8pt，文本高 650.4pt）

| PDF 编号 | 文件 | 页 | 高度（含图注） | 占文本高 |
| --- | --- | --- | --- | --- |
| 图 1 | fig1 | 2 | 230pt | 35% |
| 表 1 | table1 | 5 | 231pt | 36% |
| 表 2 | instr | 6 | 325pt | 50% |
| 图 2 | fig4 | 7 | 283pt | 44% |
| 图 3 | fig2 | 8 | 207pt | 32% |
| 图 4 | fig5 | 9 | 208pt | 32% |

- 6 个浮动体合计约 1484pt，相当于 2.3 页文本高。
- 四张图原尺寸宽 7.0–8.0 英寸，按通栏宽 6.75 英寸缩放。表 1 与 instr 表都比单栏宽，所以也用通栏。
