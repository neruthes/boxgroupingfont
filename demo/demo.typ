#import "@preview/vtzone:0.1.0"

#set page(
  paper: "a4",
  margin: (x: 22mm, y: 18mm),
)

#set text(
  font: (
    "BoxGroupingFont",
    "Noto Serif CJK SC",
  ),
  size: 11pt,
  lang: "zh",
)

#set par(leading: 1.5em)

// 打码字符：使用 BoxGroupingFont 的 PUA 字符
#let mask = text.with(
  font: "BoxGroupingFont",
  // size: 19pt,
)

= BoxGroupingFont 字形示例

本文用于展示 BoxGroupingFont 在中文文档中的加长矩形打码效果。

== 横排示例

申请人姓名\u{E000}\u{E001}\u{E002}，身份证号310101\u{E000}\u{E001}\u{E001}\u{E001}\u{E002}，相关资料已另行归档。



经核实，所提交的证明材料与申请记录一致。

== 竖排示例

以下示例使用 `vtzone` 展示竖排打码效果。

#vtzone.vtzone(
  [
    申请人姓名\u{E003}\u{E004}\u{E005}，身份证号310101\u{E003}\u{E004}\u{E004}\u{E004}\u{E005}，相关资料已另行归档。
  ],
)

== 字形对照表

#table(
    columns: 3,
    align: (auto,auto,auto,),
    table.header([PUA 编码], [Glyph], [形状说明],),
    table.hline(),
    [`U+E000`], [g1], [左、右、下三边],
    [`U+E001`], [g2], [g1 顺时针旋转 90°],
    [`U+E002`], [g3], [g1 顺时针旋转 180°],
    [`U+E003`], [g4], [g1 顺时针旋转 270°],
    [`U+E004`], [g5], [左、右两条竖线],
    [`U+E005`], [g6], [上、下两条横线],
  )

横排组合：`g1 + g6 + … + g6 + g3`

竖排组合：`g4 + g5 + … + g5 + g2`


#pdf.attach("/_dist/BoxGroupingFont.ttf")