# CampusMart — 校园零售结账规则引擎与零依赖 BDD 测试实践

**CampusMart** 是一个基于 Python 3.10+ 标准库实现的校园零售结账规则引擎与行为驱动开发（BDD）测试项目。项目围绕精准金融计算、边界条件防御校验、端到端结账编排以及零第三方依赖的 Gherkin 验收引擎展开，完整实现并验证了 5 项核心业务规则（User Stories / Functional Requirements）。

项目**核心运行与测试完全基于 Python 标准库**（无需安装第三方依赖即可开箱运行），包含：
- **领域业务层 (`campusmart/`)**：高精度的价格舍入、角色折扣、运费计算、积分过期、支付方式判断与 `CheckoutService` 端到端结账编排，以及命令行演示入口 `python -m campusmart`。
- **Gherkin 验收规范 (`features/`)**：5 份 `.feature` 场景文件，共 **18 个 BDD 验收场景**。
- **自动化测试层 (`tests/`)**：覆盖正向边界、异常类型/负数校验、Gherkin 解析器防护与端到端结账编排的单元测试与 **18 个 BDD 验收测试**，并内置轻量级 Gherkin 执行器，可按需生成 HTML/JSON 测试报告。

---

## 一、项目核心业务总览

本项目实现了 CampusMart 结账业务规格中的 5 个核心用户故事（User Story）及端到端服务编排：

| 用户故事 | 功能需求编号 | 核心模块 | 实现的业务行为 |
| --- | --- | --- | --- |
| **US133** | `FR-3.3` | `CheckoutPricing` | 结账应付总额采用 **Half-Up（四舍五入）** 保留 **2 位小数**；套装单价（Bundle Unit Price）允许展示 **3 位小数**。 |
| **US141** | `FR-4.1` | `CheckoutPricing` | 仅对 **教科书（Textbook）** 应用角色折扣：学生享 **10%**、教职工享 **12%**；兼具学生与教职工双重身份时，**仅按较高的 12% 折扣计算一次**（不叠加）。 |
| **US143** | `FR-4.3` | `CheckoutPricing` | **校内自提（Campus Pickup）** 一律免运费；**标准配送（Standard Shipping）** 在折后商品总额达到 **AUD 50.00 及以上**时免运费，否则收取配置的标准运费。 |
| **US153** | `FR-5.3` | `LoyaltyBalance` | 普通会员在账户连续 **12 个日历月**无活动后积分清零；**校友（Alumni）** 豁免过期规则，长期不活跃仍保留积分。 |
| **US161** | `FR-6.1` | `CheckoutPayments` | 结账默认提供 **Card** 和 **PayPal**；应付金额在 **AUD 300.00 及以下**时提供 **Pay Later**；教职工（含双重身份）不受 AUD 300.00 上限限制。 |
| **端到端** | — | `CheckoutService` | 将购物车明细（`CartItem`）、折扣、运费、统一舍入、支付方式与积分校验串联为完整 `OrderSummary`。 |

---

## 二、目录结构与模块说明

```text
CampusMart/
├── .gitignore                             # 忽略 __pycache__、构建产物与按需生成的 reports/
├── LICENSE                                # MIT 开源协议
├── pyproject.toml                         # Python 打包与可选开发依赖配置
├── README.md                              # 项目说明文档（本文件）
├── campusmart/                            # 核心业务代码包
│   ├── __init__.py                        # 统一导出公共类与枚举
│   ├── __main__.py                        # CLI 演示入口（python -m campusmart）
│   ├── shopper_role.py                    # 购物者角色枚举（CUSTOMER / STUDENT / STAFF / STUDENT_STAFF）
│   ├── checkout_pricing.py                # 价格舍入、教科书折扣、运费计算（FR-3.3 / FR-4.1 / FR-4.3）
│   ├── loyalty_balance.py                 # 积分 12 个月不活跃过期与校友豁免（FR-5.3）
│   ├── checkout_payments.py               # 结账支付方式与 Pay Later 限额规则（FR-6.1）
│   └── checkout_service.py                # 端到端结账服务（CartItem / OrderSummary / CheckoutService）
├── features/                              # Gherkin BDD 业务场景规范（18 个验收场景）
│   ├── US133-checkout-rounding.feature    # 结账舍入与套装单价（4 个场景）
│   ├── US141-textbook-discounts.feature   # 教科书角色折扣（4 个场景）
│   ├── US143-delivery-charges.feature     # 免运费与校内自提（3 个场景）
│   ├── US153-loyalty-expiry.feature       # 会员积分过期（3 个场景）
│   └── US161-payment-options.feature      # 结账支付选项（4 个场景）
└── tests/                                 # 自动化测试套件
    ├── test_checkout_pricing.py           # CheckoutPricing 单元测试（正向边界 + 异常校验）
    ├── test_checkout_payments.py          # CheckoutPayments 单元测试（正向边界 + 异常校验）
    ├── test_loyalty_balance.py            # LoyaltyBalance 单元测试（正向边界 + 异常校验）
    ├── test_checkout_service.py           # CheckoutService 与 CLI 端到端单元测试
    ├── test_acceptance_runner.py          # Gherkin 解析器语法防护与参数转换单元测试
    ├── test_acceptance.py                 # 将 18 个 Gherkin 场景接入 unittest 的入口
    └── acceptance/                        # BDD 验收测试引擎与步骤定义
        ├── __main__.py                    # CLI 入口（支持 python -m tests.acceptance）
        ├── gherkin_runner.py              # 零依赖 Gherkin 解析器、步骤注册表与报告生成器
        ├── feature_parameters.py          # 自定义参数类型转换（{aud}, {shopperRole} 等）
        ├── checkout_rounding_steps.py     # US133 步骤定义
        ├── textbook_discount_steps.py     # US141 步骤定义
        ├── delivery_charge_steps.py       # US143 步骤定义
        ├── loyalty_expiry_steps.py        # US153 步骤定义
        └── payment_option_steps.py        # US161 步骤定义
```

> 注：运行 `python -m tests.acceptance` 时会按需生成 `reports/bdd-report.html` 与 `reports/bdd-report.json`，该目录已列入 `.gitignore`，不作为源码文件提交至版本库。

---

## 三、五条核心业务规则与防御性设计

在零售系统开发与自动化测试实践中，**需求歧义消除**、**边界值分析（Boundary Value Analysis）**与**防御性输入校验**是保证计算一致性的关键：

### 1. US133 / FR-3.3：结账金额舍入与套装单价
- **核心代码**：`CheckoutPricing.round_checkout_total()`、`CheckoutPricing.bundle_display_price()`
- **为什么不能用 Python 的 `float` 和内置 `round()`？**
  1. `float` 存在二进制表示误差（如 `0.1 + 0.2 != 0.3`），金融计算必须使用 `decimal.Decimal`。所有金额接口均显式校验输入必须为有限且非负的 `Decimal`，拒绝 `float`、`int`、`bool`、`str`、`NaN`/`Infinity` 或负数。
  2. Python 内置的 `round()` 和 `Decimal` 默认舍入模式都是 **Banker's Rounding（`ROUND_HALF_EVEN`，四舍六入五成双）**：在默认模式下，`24.985` 会舍入成 `24.98` 而非 `24.99`。
  3. 本项目需求明确要求 **Half-Up（半美分向上进位）**，因此必须显式使用 `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`。
- **关键边界测试**：
  - `24.995` → `25.00`（奇数位后遇 5 进位）
  - `24.985` → `24.99`（偶数位后遇 5 同样进位，专门用于区分 `HALF_UP` 与 `HALF_EVEN`）
  - `24.994` → `24.99`（小于半美分舍去）
  - `20` → `20.00`（始终格式化为 2 位小数）
  - 套装单价 `3.125` → 展示 `3.125`（保留 3 位小数），购买 3 件时先按高精度算出 `6.375`，最终结账时**只舍入一次**得 `6.38`。

### 2. US141 / FR-4.1：教科书角色折扣
- **核心代码**：`CheckoutPricing.apply_role_discount()`
- **业务规则**：
  - 仅当商品类别为 `ProductCategory.TEXTBOOK` 时享受折扣；文具（`STATIONERY`）、零食（`SNACK`）等非教科书商品保持原价。
  - 折扣率：`STUDENT` 为 `10%`；`STAFF` 与 `STUDENT_STAFF` 均为 `12%`；普通 `CUSTOMER` 为 `0%`。
  - **双重身份不叠加**：同时具备学生和教职工身份（`STUDENT_STAFF`）时，只取较高的 `12%` 折扣一次，而不是 `10% + 12%` 或折上折。
  - **保留中间精度**：例如 AUD `9.99` 教科书享教职工 12% 折扣后返回精确值 `8.7912`，不提前截断，留待最终结账总额统一舍入（避免累计舍入误差）。

### 3. US143 / FR-4.3：免运费与校内自提
- **核心代码**：`CheckoutPricing.delivery_charge()`
- **业务规则**：
  - 门槛判断基于**折后、未含运费的商品总额**（`post_discount_merchandise_total`）。
  - 选择 `CAMPUS_PICKUP`（校内自提）无论金额多少一律返回 `AUD 0.00`。
  - 选择 `STANDARD_SHIPPING`（标准配送）：
    - `>= AUD 50.00` → 免运费（`AUD 0.00`）
    - `< AUD 50.00` → 收取配置的标准运费 `standard_fee`（验收场景使用 `AUD 5.00`，单元测试额外验证了可配置值 `AUD 7.25`）。
- **关键边界值**：`49.99`（收费） / `50.00`（免费） / `50.01`（免费）。

### 4. US153 / FR-5.3：会员积分过期与校友豁免
- **核心代码**：`LoyaltyBalance.available_points()`
- **业务规则**：
  - 过期日 = `last_activity` 顺延 **12 个日历月**后的对应日期（周年日）。
  - 校验积分 `points` 为非负整数（拒绝 `bool`）、`alumni` 为布尔值、`last_activity`/`balance_date` 为 `datetime.date`（拒绝 `datetime`）且 `balance_date >= last_activity`。
  - 当 `balance_date < expiry_date` 时积分有效；**到达周年日当天（`balance_date == expiry_date`）及之后**，非校友积分清零。
  - **校友豁免**：若 `alumni=True`，无论距离上次活跃多久，积分始终保留。
  - **闰日边界处理**：如果上次活跃日期是闰年的 `2024-02-29`，顺延 12 个日历月后，由于 2025 年 2 月没有 29 日，过期日落在目标月最后一天 `2025-02-28`：
    - `2025-02-27` 查询 → 仍有效（120 分）
    - `2025-02-28` 查询 → 已过期（0 分）

### 5. US161 / FR-6.1：结账支付方式与 Pay Later 限额
- **核心代码**：`CheckoutPayments.available_methods()`
- **业务规则**：
  - `Card` 与 `PayPal` 始终可用。
  - `Pay Later` 在满足以下任一条件时可用：
    1. 结账应付金额 `<= AUD 300.00`；
    2. 购物者拥有教职工身份（`role.has_staff_role()`，即 `STAFF` 或 `STUDENT_STAFF`），此时无金额上限。
- **关键边界值**：非教职工在 `299.99` / `300.00` 可用 Pay Later，`300.01` 不可用；教职工与双重身份在 `450.00` 甚至 `100000.00` 均可用。

---

## 四、BDD 验收测试架构是如何工作的？

本项目将 **单元测试** 与 **BDD 验收测试** 结合在同一个标准库工程中：

1. **业务可读的规格文件 (`features/*.feature`)**
   使用自然语言（Gherkin 语法：`Given / When / Then`）描述业务期望，产品、测试与开发均可直接阅读，例如：
   ```gherkin
   @US141
   Feature: Textbook discounts by shopper role

     Scenario: A dual-role shopper receives the higher textbook discount once
       Given a student and staff member shopping for a textbook priced at AUD 100.00
       When the shopper's role discount is applied
       Then the item costs AUD 88.00
   ```
2. **参数类型映射 (`tests/acceptance/feature_parameters.py`)**
   将自然语言片段自动转换为强类型 Python 对象：
   - `{aud}` → `Decimal`
   - `{shopperRole}` → `ShopperRole`（支持 `a customer` / `a student` / `a staff member` / `a student and staff member`）
   - `{productCategory}` → `ProductCategory`（支持 `a textbook` / `a stationery item` / `a snack`）
   - `{deliveryMethod}` → `DeliveryMethod`
   - `{isoDate}` → `datetime.date`
3. **步骤定义 (`tests/acceptance/*_steps.py`) 与解析器防护 (`tests/acceptance/gherkin_runner.py`)**
   通过 `@given`、`@when`、`@then` 装饰器把 `.feature` 中的每句话绑定到 Python 函数，每个场景使用独立的 `ScenarioContext` 保证状态隔离；解析器遇到尚未支持的 Gherkin 语法（如 `Background:`、`Scenario Outline:`、`Examples:`、`Rule:`、表格/文档块）会显式抛出 `NotImplementedError`，遇到孤立步骤会抛出 `ValueError`，避免静默漏测。
4. **双入口执行**
   - `tests/test_acceptance.py` 会动态把 18 个 `.feature` 场景注册为标准的 `unittest.TestCase` 测试方法，方便与单元测试统一运行。
   - `python -m tests.acceptance` 则以终端步骤输出格式逐行打印 `Given/When/Then` 执行结果，并按需生成 HTML/JSON 报告到 `reports/`。

---

## 五、快速运行指南

> **环境要求**：Python 3.10 及以上。`unittest` 为零依赖默认测试命令；`pytest` 属于可选开发依赖。

在项目根目录 `CampusMart/` 下打开终端：

### 1. 运行命令行结账演示（`python -m campusmart`）

```bash
python -m campusmart
python -m campusmart --role staff --delivery campus_pickup
python -m campusmart --role student_staff --points 300 --alumni --json
```

### 2. 运行全部自动化测试（默认零依赖 `unittest`）

```bash
python -m unittest discover -s tests -v
```

### 3. 单独运行 BDD 验收测试并按需生成 HTML / JSON 报告

```bash
python -m tests.acceptance
```

运行完成后，终端会逐条输出 5 个 Feature / 18 个 Scenario 的执行详情，同时在本地生成（已被 `.gitignore` 忽略的）：
- `reports/bdd-report.html`（可用浏览器直接打开查看）
- `reports/bdd-report.json`（结构化测试结果）

### 4. 使用可选的 `pytest` 运行器（需额外安装开发依赖）

```bash
pip install -e ".[dev]"
pytest -v
```

---

## 六、代码调用示例

```python
from datetime import date
from decimal import Decimal

from campusmart import (
    CartItem,
    CheckoutPayments,
    CheckoutPricing,
    CheckoutService,
    DeliveryMethod,
    LoyaltyBalance,
    ProductCategory,
    ShopperRole,
)

# 1. 教科书角色折扣（FR-4.1）：教职工购买 AUD 9.99 教科书
discounted = CheckoutPricing.apply_role_discount(
    Decimal("9.99"), ProductCategory.TEXTBOOK, ShopperRole.STAFF
)
print("折后精确价格:", discounted)  # 8.7912

# 2. 结账最终金额 Half-Up 舍入（FR-3.3）
total_due = CheckoutPricing.round_checkout_total(discounted)
print("最终应付金额:", total_due)  # 8.79

# 3. 运费计算（FR-4.3）
shipping = CheckoutPricing.delivery_charge(
    Decimal("50.00"), DeliveryMethod.STANDARD_SHIPPING, Decimal("5.00")
)
print("标准配送运费:", shipping)  # 0.00

# 4. 积分过期检查（FR-5.3）：闰日活跃边界
points = LoyaltyBalance.available_points(
    120, alumni=False, last_activity=date(2024, 2, 29), balance_date=date(2025, 2, 28)
)
print("可用积分:", points)  # 0

# 5. 支付方式检查（FR-6.1）
methods = CheckoutPayments.available_methods(Decimal("450.00"), ShopperRole.STUDENT_STAFF)
print("可用支付方式:", [m.label for m in methods])  # ['Card', 'PayPal', 'Pay Later']

# 6. 端到端结账编排（CheckoutService）
summary = CheckoutService.calculate_order(
    items=[
        CartItem("Algorithms Textbook", Decimal("49.99"), 1, ProductCategory.TEXTBOOK),
        CartItem("Grid Notebook", Decimal("4.50"), 2, ProductCategory.STATIONERY),
        CartItem("Trail Mix", Decimal("3.25"), 1, ProductCategory.SNACK),
    ],
    role=ShopperRole.STUDENT,
    delivery_method=DeliveryMethod.STANDARD_SHIPPING,
    loyalty_points=120,
    last_activity=date(2026, 1, 15),
    balance_date=date(2026, 6, 1),
)
print("应付总额:", summary.total_due, "可用积分:", summary.usable_loyalty_points)
```
