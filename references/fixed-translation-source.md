# 固定多国家翻译源

本 Skill 默认使用以下飞书多维表格，除非用户明确指定新的固定翻译源：

- 链接：`https://micoworld.feishu.cn/base/Bkm6bOmIqaAhwRsoAyxc52W8neb?table=tblLe6vIkJR8xqVP&view=vew6wwDq3C`
- Base：`Bkm6bOmIqaAhwRsoAyxc52W8neb`
- Table：`tblLe6vIkJR8xqVP`
- View：`vew6wwDq3C`
- 位置：`H5活动翻译 → 十二星座常规活动`

## 字段读取规则

- 使用需求文档提供的精确 `Key` 查询，不修正 Key 的拼写。
- `constellation_collcet_...` 中的 `collcet` 是现有正式 Key 的一部分。
- 文案取值顺序：该语种的 `OP corrected` 或运营修订值 → 译者提交值。
- `Android`、`iOS`、`文档状态`、`翻译状态` 等状态列只用于校验，不得作为展示文案。
- 查询结果为空、未返回或仍未完成时，记录国家和 Key，并停止该国家的生产；禁止自行翻译补位。
- 模板参数只替换需求文档指定的 `{...}` 占位符。保留其余标点、大小写、空格和语序。

## 国家到语种路由

| 国家代码 | 语种 | 常用字段/语言代码 |
|---|---|---|
| ME | 阿拉伯语 | Arabic / `ar` |
| KSA | 阿拉伯语 | Arabic / `ar` |
| TR | 土耳其语 | Turkish / `tr` |
| KU | 索拉尼库尔德语 | Sorani / `ckb` |
| JP | 日语 | Japanese / `ja` |
| TH | 泰语 | Thai / `th` |
| RU | 俄语 | Russian / `ru` |
| DE | 德语 | German / `de` |
| MX | 西班牙语 | Spanish / `es` |
| FR | 法语 | French / `fr` |
| MY | 马来语 | Malay / `ms` |

当期需求出现新国家时，先在翻译表确认该国家使用的语种列，再把该映射记录进本期 `resource-ledger.json`；不得仅凭国家代码猜测。

## 首页弹窗按钮固定文案

首页弹窗按钮是固定国家映射，不从活动 Key、Figma 模板旧文字或机器翻译中推断。按国家代码精确取用下表；保留原始大小写、重音符号和书写形式。

| 国家代码 | 按钮文案 |
|---|---|
| ME | `انطلق` |
| KSA | `انطلق` |
| TR | `Tıkla` |
| JP | `チェック` |
| FR | `Vérifier` |
| MX | `Controlar` |
| MY | `Semak` |
| TH | `ตรวจสอบ` |
| DE | `Überprüfen` |
| RU | `Проверять` |
| KU | `بەشداریی بکە` |

- ME 和 KSA 共用阿拉伯语文案，但仍按两个国家分别记录和验收。
- 只允许选择与当前国家代码完全匹配的一项；不得因语种相同而跨国家复用其他按钮文案。
- 当前国家不在表中时，将该国首页弹窗标记为 `BLOCKED_MISSING_POPUP_BUTTON_COPY`，其他不受影响的资源位可以继续制作。
- QA 必须检查按钮文字非空、语种正确，且不含模板国家的残留文字。

## 每次读取检查

1. 确认链接中的 Base、Table 和 View 与本文件一致。
2. 确认需求中的每个 Key 均能精确命中一条记录。
3. 确认每个上线国家都能路由到唯一语种列。
4. 若包含首页弹窗，确认每个上线国家均命中“首页弹窗按钮固定文案”映射。
5. 保存所采用的最终文案和来源字段，便于 QA 回查。
