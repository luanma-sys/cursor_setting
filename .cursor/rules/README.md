# Cursor Rules 说明

本目录包含 Cursor IDE 的规则文件，用于指导 AI 的行为和代码生成。

## 目录结构

```
.cursor/rules/
├── global-code-style.mdc        # 全局代码风格规范（始终生效）
├── work-file-generation.mdc     # 工作文件生成规则（始终生效）
├── add-rules-commands-skills.mdc # 新增 Rules/Commands/Skills 规范
└── roles/                        # 角色规则目录
    ├── workflow/             # 工作流相关角色
    │   └── orchestrator.mdc  # 工作流编排者
    ├── skills/               # 技能相关角色
    │   └── executor.mdc      # 技能执行者
    ├── review/               # 审查相关角色
    │   └── code-reviewer.mdc # 代码审查者
    └── documentation/        # 文档相关角色
        └── writer.mdc        # 文档编写者
```

## 文件说明

### 全局规则

- **`global-code-style.mdc`** - 全局代码风格规范
  - 始终生效（`alwaysApply: true`）
  - 规范代码风格、命名、输出格式等
  - 适用于所有代码生成和对话场景

- **`work-file-generation.mdc`** - 工作文件生成规则
  - 始终生效（`alwaysApply: true`）
  - 规范 AI 生成的工作文件保存位置（`AI_GENERAL/` 目录）
  - 适用于所有文件生成场景

- **`add-rules-commands-skills.mdc`** - 新增 Rules/Commands/Skills 规范
  - 智能应用（根据描述判断相关性）
  - 说明如何正确创建和配置 Rules、Commands 和 Skills
  - 确保符合 Cursor 官方文档要求
  - 适用于创建新的配置文件时

### 角色规则（按作用分类）

这些规则定义了在不同场景下 AI 应该扮演的角色，按作用分类到不同子目录：

#### 工作流相关 (`roles/workflow/`)
- **`orchestrator.mdc`** - 工作流编排者
  - 用于需要多步骤协作的复杂任务
  - 智能应用（根据描述判断相关性）

#### 技能相关 (`roles/skills/`)
- **`executor.mdc`** - 技能执行者
  - 用于执行具体的技能操作（文件处理、API 调用等）
  - 智能应用

#### 审查相关 (`roles/review/`)
- **`code-reviewer.mdc`** - 代码审查者
  - 用于代码审查和质量检查
  - 智能应用

#### 文档相关 (`roles/documentation/`)
- **`writer.mdc`** - 文档编写者
  - 用于文档生成和 API 说明
  - 智能应用

## 如何添加新规则

1. 在此目录下创建新的 `.md` 或 `.mdc` 文件
2. 添加 frontmatter 元数据：
   ```markdown
   ---
   description: "规则描述，用于智能匹配"
   alwaysApply: false  # 或 true
   globs: ["*.ts"]     # 可选：文件模式
   ---
   ```
3. 编写规则内容
4. 在 Cursor Settings 中查看和管理

## 规则应用优先级

根据 Cursor 文档，规则按以下顺序生效：
1. **Team Rules**（团队规则）
2. **Project Rules**（项目规则，本目录）
3. **User Rules**（用户规则）

所有适用规则会被合并，前面的来源具有更高优先级。

