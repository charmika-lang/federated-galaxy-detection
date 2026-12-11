import { Routes, Route } from "react-router-dom";
import Home from "@/pages/Home";
import Analysis from "@/pages/Analysis";
import Anomalies from "@/pages/Anomalies";
import Federated from "@/pages/Federated";
import Evaluation from "@/pages/Evaluation";
import Datasets from "@/pages/Datasets";
import { ResearchModeProvider } from "@/lib/researchContext";

export default function App() {
  return (
    <ResearchModeProvider>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/analysis" element={<Analysis />} />
        <Route path="/anomalies" element={<Anomalies />} />
        <Route path="/federated" element={<Federated />} />
        <Route path="/evaluation" element={<Evaluation />} />
        <Route path="/datasets" element={<Datasets />} />
      </Routes>
    </ResearchModeProvider>
  );
}