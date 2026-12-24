# 10 分鐘 Demo＋3 分鐘 Q&A
|時間|內容|
|---|---|
|0–1|企業 Service Desk 痛點|
|1–2|架構：Agent、RAG、MCP、SQLite|
|2–4:30|VPN timeout create ticket，先待核准、再建立 SIM 工單|
|4:30–5:15|VPN restart：拒絕高風險操作|
|5:15–7:15|帳號被鎖住：v1 無引用，v2 KB-09，80%→100%|
|7:15–8:15|勾選第一步暫停、保存 Task ID，續跑|
|8:15–9:15|Docker 與真實 CI 結果、治理文件|
|9:15–10|總結與限制|

Q&A：RAG 用 TF-IDF sparse vectors 與餘弦相似度。MCP 分離工具服務與 Agent，使用 JSON-RPC stdio 協議子集。工單經人工審核，無真實高風險工具。SQLite 原子提交每一步。改善為人工審核的規則修正，小樣本 100% 非普遍結果。預設為規則式 Agent，非 LLM 自主規劃。
