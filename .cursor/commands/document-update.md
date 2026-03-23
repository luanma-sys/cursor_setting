# 更新设计文档

## 目的

根据 Document ID 更新已有的技术设计文档。

## 使用方式

在聊天输入框中输入：`/update-design-doc` 后面跟 Document ID

### 传参方式（必填）

**Document ID**：`/update-design-doc {document-id}`
   - 格式：`{任务名}-{时间戳}`（如：`游服证书管理-20260224_142444`）
   - 这是生成文档时返回的 Document ID

### 可选参数

- `--section` 或 `-s`：指定要更新的章节（如：`--section "High-Level Design"`）
   - 如未指定，Agent 将根据用户输入自动判断要更新的章节
- `--output` 或 `-o`：指定输出基础路径（如未指定，使用原文档路径）

## 行为要求（给 Agent）

1. **参数验证**
   - **必填参数检查**：必须提供 Document ID，否则只输出参数说明，不执行
   - 解析参数：
     - Document ID 格式：`{任务名}-{时间戳}`

2. **查找文档**
   - 根据 Document ID 查找文档文件夹
   - **查找路径（优先级从高到低）**：
     1. `AI_GENERAL/design/{document-id}/`
     2. `doc/design/{document-id}/`
     3. 当前目录下递归查找 `{document-id}/` 文件夹
   - 如果找不到文档，输出错误提示：
     ```
     错误：未找到 Document ID 为 "{document-id}" 的文档
     请检查 Document ID 是否正确，或使用 /document-design 命令创建新文档
     ```

3. **读取现有文档**
   - 读取 `design.md` 文件内容（UTF-8编码）
   - 解析文档结构，识别各章节
   - 提取文档元信息（任务名、任务ID等）

4. **获取更新内容**
   - 从用户输入中提取要更新的内容
   - 如果指定了 `--section` 参数，只更新指定章节
   - 如果未指定章节，根据用户输入自动判断要更新的章节：
     - 关键词匹配：识别"背景"、"目标"、"架构"、"详细设计"、"替代方案"、"风险"、"时间线"等
     - 上下文分析：根据用户描述的内容类型判断对应章节

5. **更新文档**
   - 保留文档原有结构和未更新的章节
   - 更新指定章节的内容
   - 更新文档元信息（如最后修改时间）
   - 保持文档格式一致性

6. **保存文档**
   - 保存到原文档位置（`{document-id}/design.md`）
   - 使用 UTF-8 编码保存
   - 如果指定了 `--output` 参数，保存到新位置（但保留原 Document ID）

7. **输出结果**
   - 返回更新后的文件路径
   - 输出更新的章节列表
   - 输出格式示例：
     ```
     文档已更新：
     - Document ID: {document-id}
     - 文件: {文件路径}
     - 已更新章节: {章节列表}
     ```

## 支持的章节

- Background & Motivation（背景与动机）
- Goals & Non-Goals（目标与非目标）
- High-Level Design（高层设计）
- Detailed Design（详细设计）
- Alternatives Considered（考虑的替代方案）
- Risks & Mitigations（风险与缓解措施）
- Timeline（时间线）

## 注意事项

- 所有文件编码必须为 UTF-8
- Document ID 必须与生成文档时返回的 ID 完全一致
- 更新文档时会保留原有结构和未更新的章节
- 如果文档中包含 UML 图表，更新时不会自动重新生成，需要手动更新或重新生成
- 建议在更新前备份原文档

## 使用示例

```
# 更新整个文档（根据用户输入自动判断章节）
/update-design-doc 游服证书管理-20260224_142444
请更新架构设计部分，添加新的组件说明...

# 更新指定章节
/update-design-doc 游服证书管理-20260224_142444 --section "High-Level Design"
添加新的架构组件...

# 更新多个章节（在对话中说明）
/update-design-doc 游服证书管理-20260224_142444
请更新背景说明和风险分析部分...
```

