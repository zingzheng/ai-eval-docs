"""统计 JD 语料库中各能力关键词出现在多少份 JD 里。

用法: python research/jd_tally.py
输入: research/jd-corpus.md（每份 JD 以 "## <ID> " 开头）
输出: Markdown 表格（JD 份数 + 命中该关键词的 JD 编号）

说明: 只做字面匹配，不含语义推断；标题行（含部门名）不参与匹配。
"""
import re
import sys
from pathlib import Path

CORPUS = Path(__file__).with_name("jd-corpus.md")

# (能力项, 正则)
CATEGORIES = [
    ("评测集 / Benchmark / 数据集建设", r"评测集|测试集|[Bb]enchmark|数据集"),
    ("归因 / Badcase / 根因定位", r"归因|[Bb]ad ?[Cc]ase|负面案例|负反馈|根因|定位失败|定位问题"),
    ("LLM 裁判 / 自动评分 / Rubric", r"[Jj]udge|裁判|自动评分|模型评分|[Rr]ubric|Auto-Rater"),
    ("人工评审 / 标注 / 专家", r"人工|标注|人评|专家"),
    ("评测环境 / 沙箱 / 容器", r"沙箱|[Ss]andbox|容器|Docker|Kubernetes|环境隔离|运行环境|环境构造|环境漂移"),
    ("轨迹 / Trace / 可观测", r"轨迹|[Tt]race|日志|链路追踪|可观测|回放"),
    ("回归 / CI / 门禁 / 发布验收", r"回归|CI|门禁|发布验收|发版"),
    ("Harness / 上下文 / 记忆 / 工具编排", r"[Hh]arness|上下文|记忆|工具编排|Context Engineering"),
    ("成本 / 耗时 / 延迟", r"成本|耗时|延迟"),
    ("统计 / 置信区间 / 显著性 / 一致性", r"置信区间|显著性|一致性|统计分析|实验设计|对照实验"),
    ("点名公开基准或评测框架", r"SWE-bench|Terminal-Bench|OSWorld|τ-bench|AgentBench|GAIA|WebArena|HumanEval|MMLU|JobBench|HELM|Harbor|OS-Harm"),
    ("安全 / 越权 / 合规 / 脱敏", r"安全|越权|(?<!结)合规|脱敏"),
    ("线上数据 / 用户反馈 / A-B 实验", r"线上|A/?B ?[Tt]est|A/B|真实用户|用户反馈|灰度"),
    ("平台 / 流水线 / 调度 / 自动化", r"平台|流水线|调度|自动化"),
    ("后端 / 编程 / 工程实现", r"Python|Java|Go/|编程|编码|后端|工程化|开发能力"),
    ("可复现 / 可追踪 / 可解释", r"可复现|可追踪|可解释|可观测"),
    ("污染防控 / 饱和", r"污染|饱和"),
    ("评测方法论 / 评测标准 / 评分标准", r"评测标准|评分标准|评估标准|评分规则|验收标准|方法论"),
]


def load():
    text = CORPUS.read_text(encoding="utf-8")
    blocks = re.split(r"^## (?=[A-Z]\d+ )", text, flags=re.M)
    jds = {}
    for block in blocks:
        m = re.match(r"([A-Z]\d+) (.+)", block)
        if m:
            # 去掉标题行：标题里的部门名（如 "AI数据与安全"）不属于岗位要求。
            jds[m.group(1)] = (m.group(2).strip(), block[m.end():])
    return jds


def main():
    jds = load()
    n = len(jds)
    print(f"JD 份数: {n}；ID: {', '.join(jds)}\n")
    print("| 能力项 | 命中 JD 数 | 占比 | 命中的 JD |")
    print("|---|---|---|---|")
    for name, pattern in CATEGORIES:
        rx = re.compile(pattern)
        hit = [k for k, (_, body) in jds.items() if rx.search(body)]
        print(f"| {name} | {len(hit)}/{n} | {len(hit) / n:.0%} | {' '.join(hit)} |")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
