# 命名、导出与 QA 规则

## Figma 画板命名

沿用当前资源位文件的命名规则：

- `{CC}/礼物面板banner-常规礼物`
- `{CC}/礼物面板banner-彩蛋礼物`
- `{CC}/Chatroom banner`
- `{CC}/弹窗`
- `{CC}/live banner`

其中 `{CC}` 使用大写国家代码。Live banner 也必须进入对应国家命名空间，不使用 `live banner-{cc}` 旧格式。若本次需求新增资源位，名称以本次 Figma 中对应生产画板的名称为准，并在台账中记录。

## 当前基线尺寸

以下尺寸只用于发现意外变化。每次生产仍以用户本次提供的 Figma 为准。

| 资源位 | 当前基线尺寸 |
|---|---:|
| 礼物面板banner-常规礼物 | 750×220 |
| 礼物面板banner-彩蛋礼物 | 750×220 |
| Chatroom banner | 710×180 |
| 弹窗 | 750×840 |
| live banner | 120×120 |

当期 Figma 明确改变尺寸时，接受新尺寸并在 `QA-REPORT.md` 标记“按当期 Figma 更新”；不要强制改回基线。

## 本地导出结构

```text
<zodiac>-resource-slots/
├── CC/
│   ├── 礼物面板banner-常规礼物.png
│   ├── 礼物面板banner-彩蛋礼物.png
│   ├── Chatroom banner.png
│   ├── 弹窗.png
│   └── live banner.png
├── rewards/
│   └── <square-transparent-reward>.png
├── resource-ledger.json
└── QA-REPORT.md
```

## 国家 × 资源位完整性

期望资源位总数必须从当期需求计算：

`总数 = Σ(每个国家在需求中要求的资源位数量)`

不要默认所有国家数量相同。导出后逐项对照需求台账，缺一张即为未完成。

## 交付物一致性

- 以需求台账为清单，逐项比对 Figma 画板名、本地导出路径、`resource-ledger.json`、`QA-REPORT.md` 和 ZIP 条目；六处必须一一对应。
- 改名或修正规则时，删除旧路径下的同一资源位，不保留“新旧两套都能找到”的模糊状态。
- `QA-REPORT.md` 必须反映实际检查结果。Figma 未写入、PNG 未重新导出或 ZIP 未重建时，对应项仍为 `pending`，不得提前写成通过。
- ZIP 创建后必须做完整性测试，并确认 ZIP 中没有本地导出目录之外的过期文件。

## 单图 QA

- 文件名与 Figma 画板名、国家代码规则一致。
- Live banner 的 Figma 画板名为 `{CC}/live banner`，本地导出为 `CC/live banner.png`；不得残留 `live banner-{cc}` 旧名称或根目录文件。
- PNG 像素尺寸与当期 Figma 导出设置一致。
- 星座名称、日期、按钮、数量、抽数和全部正文来自正确国家的正式翻译。
- 文案无截断、溢出、异常挤压或遮挡。
- 两类礼物面板 banner 的“活动解释文案”均在文本框内垂直居中；其他国家为左对齐，ME、KSA、KU 为右对齐，文字框坐标和尺寸未因对齐调整而改变。
- 两类礼物面板 banner 的“活动解释文案”字号均不小于 16 px；长文案不得通过缩小到 16 px 以下来解决换行或溢出。
- 镜像国家中，原本左对齐的段落文字已改为右对齐，原本居中对齐的文字仍保持居中。
- ME、KSA、KU 的左右内容组、信息层级和视觉动线为从右至左，背景及纯装饰组件已沿画板水平中轴镜像；其他国家保持从左至右且未被误镜像。
- ME、KSA、KU 的文字、数字、Logo、奖励图、人物和徽章保持正向，没有因背景或布局镜像而出现反字、反向数字或镜像素材。
- 奖励组合符合该国家所属分组；奖励图不是旧占位图。
- Chatroom banner 的奖励只来自同国 `礼物面板banner-常规礼物`：可见奖励数量、顺序和图片逐一一致，每个奖励的背景框、奖励图及模块内数量或状态图层作为同一完整子树复制，没有裸奖励图、重画背景框、跨国家或跨资源位借用。
- Chatroom banner 若为适配安全区缩放或移动奖励，只对完整奖励模块整体等比变换；模块内部相对位置与宽高比不变。ME、KSA、KU 按 RTL 空间顺序摆放，但背景框和奖励图本身保持正向。
- Chatroom banner 的完整奖励模块以“背景框 + 奖励图”整体外接边界为测量对象，底边距画板底部固定为 24 px；使用几何计算复核，允许的浮点误差不超过 0.01 px。不得按奖励主体内部透明像素、单独奖励图或背景框内部内容区测量。
- 首页弹窗只有 1 个可见奖励时，奖励节点的实际水平几何中心与弹窗画板的水平中线重合；多奖励弹窗按国家阅读顺序排列。
- 主视觉、Logo、安全区、按钮状态和导出倍率未被误改。
- 阿拉伯语和索拉尼语按设计稿定义的 RTL 行为检查，不仅检查文字内容。

## 奖励图 QA

- 格式为 PNG。
- 宽度等于高度。
- 存在 Alpha 通道和透明像素。
- 四角透明，主体不触边。
- 主体比例未被拉伸，主体内容未被裁切。
- 所有奖励图分别输出、分别审计。

## 台账最小示例

```json
{
  "country_code": "RU",
  "target_zodiac": "virgo",
  "resource_slot": "Chatroom banner",
  "translation_key": "constellation_collcet_2026_19",
  "placeholder_values": {},
  "local_activity_time": "以本期需求为准",
  "reward_group": "以本期需求为准",
  "reward_image_source": "需求文档中的原始奖励图",
  "chatroom_reward_source": "RU/礼物面板banner-常规礼物（完整背景框与奖励图模块）",
  "chatroom_reward_bottom_gap": 24,
  "reading_direction": "LTR",
  "background_mirror": false,
  "figma_template_node": "当期节点 ID",
  "output_name": "RU/Chatroom banner.png",
  "qa_status": "pending"
}
```
