import { Router } from "express";
export const router = Router();
router.get("/api/projects/:projectId/report", requireUser, async (req, res) => {
  const report = await db.report.findFirst({ where: { projectId: req.params.projectId } });
  if (!report) return res.status(404).json({ error: "not found" });
  return res.json(report);
});
