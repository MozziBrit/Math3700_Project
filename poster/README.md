# A1 海报交付说明 — Sparse PCA for Interpretable Urban Mobility

## 一、文件清单

| 文件 | 用途 |
| --- | --- |
| `poster_sparse_pca_xiamen_A1.pdf` | **打印用**。A1 竖版 594×841 mm，单页，字体已全部嵌入 |
| `poster_sparse_pca_xiamen_A1.pptx` | **可编辑源文件**。PowerPoint 直接打开，改字改色不用重排 |
| `preview_A1.png` | 预览图（2480×3511 px），发微信 / 给老师看用 |
| `figures/` | 海报用的 7 张图，400–500 dpi，报告里可直接引用 |
| `build_poster.py` | 重新生成 pptx（尺寸、坐标、文案都在里面） |
| `figs.py` / `fig_formula.py` / `fig_ml2.py` | 重新生成数据图 / 公式图 / 第 7 节对照图（α 曲线直接读 `outputs/alpha_scan.csv`） |

数据图来自仓库根目录的 `outputs/`：`model_comparison.csv`、`spatial_stats.csv` 等由
`python run_pipeline.py --only model_comparison spatial_stats` 生成。

## 二、已经设好的内容

- **GitHub 链接**：页脚白色卡片已写 `github.com/MozziBrit/Math3700_Project`。
- **署名**：右上角 `Shimo Wang · ID 1306043 · wangshimo@kean.edu`，与教务处不一致时再改。

## 三、这一版相对你最初那版，改了什么

| # | 原稿 | 现在 | 理由 |
| --- | --- | --- | --- |
| 1 | 16:9 幻灯片 | A1 竖版三栏 | 海报 session 的标准幅面；16:9 放大到 A1 字会太小 |
| 2 | 第 1 节是动机（45% 出行、为什么调度难） | 改成 **Q1 解释度 / Q2 可用性** 两个问题 | 动机属于报告正文；海报直接进问题 |
| 3 | 表 2：α=0.05 的 "98.0% 方差" 比 α=0.01 的 89.7% 还高 | 改用 **2 成分重构 R²**（α=0.01 → 88.1%） | 稀疏成分不正交，方差份额不能相加；原指标有误导性 |
| 4 | 隐含"稀疏特征和 dense 一样准"（F1 都是 0.931） | **6 学习器 × 3 表征** 对照，见第 7 节热力图 | 两成分 sparse PCA 在 α=0.01 时退化成 dense（载荷逐位相同），原来的比较是同义反复 |
| 5 | 空间分布只做定性描述 | Moran's I + 邻接同模式检验 | I = 0.17–0.35（p<0.001），但相邻同标签只 44%（随机 42%，p=0.15）→ 得分平滑、标签交织 |
| 6 | 无 limitations | 第 9 节「Conclusion and limitations」：结论段 + 三条局限 + 一行收尾 | rubric 的 Q&A / Defense 占 10% |
| 7 | 4 条参考文献，其中 2 条信息有误 | **5 条**：2026 数据论文、2025 调度、2020 求解器、2006 原始 SPCA、1950 Moran，全部核对过 | 原 [2] 期刊写成 ESWA，实际是 IEEE T-ITS；原 [3] 标题少了 tidal / spatial distribution。删掉的是 Jolliffe 2003（与 Zou 重复）、Breiman 2001（六个学习器里只有 RF 被点名，引一条反而不一致）、Pedregosa 2011（软件引用，页脚已写 scikit-learn 版本） |

## 四、第 7 节怎么读（答辩会问）

- 热力图每格 = 该学习器在该表征上的 **5 折平均 F1**；折间 SD 是 0.013–0.059。
- **结论 1**：sparse 与 dense 在每个学习器上都只差 ≤0.024，属于噪声量级 → 稀疏不损失精度。
- **结论 2**：天花板是 raw（线性 SVM 0.976），因为这个标签几乎线性可分（本质是总客流）。
  → 稀疏买到的不是精度，是**可读性**。
- **结论 3**：随机森林 0.952 居中游，76% 的分裂落在 level 轴上 —— 它被选作调度图的模型，
  不是因为精度最高，而是因为它输出可用的概率排序。
- **§8 怎么用**：RF 给排序（派哪些格子），模态标签给时段（什么时候派），两者合成
  "格子级、分时段"的调度规则；行政区平均会把 06:00 和 09:00 峰值的格子抹平。

被问 "0.952 和 0.935 差 0.017 算赢吗" → 答：不算，折间 SD 就有 0.02–0.03，我们的表述是
"within noise"，真正的差别在同一天的分布形状，不在第三位小数。

## 五、复现

```bash
# 仓库根目录
python run_pipeline.py --only model_comparison spatial_stats   # 出对照表与空间统计

# poster/ 目录
python figs.py && python fig_formula.py && python fig_ml2.py
python build_poster.py
```

脚本里**没有绝对路径**：它们以自身位置为准，向上找到仓库根目录读 `outputs/`，图写进
`poster/figures/`。换机器、换目录都能直接跑（需要 `MATH_PROJECT` 时才设环境变量覆盖项目根）。

`figs.py` / `fig_ml2.py` 里所有 figsize 就是最终打印尺寸（例如 172 mm 宽），
图里的字号 = 纸上的字号，所以改图不要改缩放。

## 六、打印

- 纸张 **A1**，缩放选 **100% / 实际大小**，不要"适合页面"。
- 页面已是 594×841 mm，未加出血。
- 深色块多，建议哑光相纸或 KT 板覆哑膜，避免反光。
