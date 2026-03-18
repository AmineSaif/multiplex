import React, { useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import "../css/MultiplexMultipatientLIST.css";

function MultiplexMultipatientLIST() {
    useEffect(() => {
        document.title = "GM | Multipatient Graph List";
    }, []);

    const navigate = useNavigate();
    const location = useLocation();

  const { graphData } = location.state || {};
  const graphList = Array.isArray(graphData) ? graphData : [];
  console.log("Received graph data:", graphData);
  console.log("Graph list:", graphList);


  /**
   * This function extract a value searched from a list conaining the metricLabel
   * @param {List} data The list search
   * @param {String} metricLabel The value to find
   * @returns The value found
   */
  const extractMetricValue = (data, metricLabel) => {
    const metricTrace = data.find((trace) => {
      const traceName = trace?.name;
      return (
        typeof traceName === "string" &&
        traceName.toLowerCase().includes(metricLabel.toLowerCase())
      );
    });

    if (!metricTrace || typeof metricTrace.name !== "string") {
      return "N/A";
    }

    const value = metricTrace.name.split(":").pop()?.trim();
    return value || "N/A";
  };

  const openGraphInNewTab = (graph, index) => {
    const newWindow = window.open("", "_blank");

    if (!newWindow) {
      console.error("Impossible d'ouvrir un nouvel onglet.");
      return;
    }

    const title = graph?.layout?.title?.text || `Graph ${index + 1}`;

    newWindow.document.write(
      `<html><head><title>${title}</title><script src="https://cdn.plot.ly/plotly-latest.min.js"></script></head><body>`
    );
    newWindow.document.write(
      '<div id="plotly-container" style="width: 100%; height: 100vh;"></div>'
    );
    newWindow.document.write(`
      <script>
        const plotData = ${JSON.stringify(graph)};
        Plotly.newPlot('plotly-container', plotData.data, plotData.layout);
      </script>
    `);
    newWindow.document.write("</body></html>");
    newWindow.document.close();
  };

  if (!graphList.length) {
    return (
      <div>
        <div className="mml-container">
          <h2 className="mml-title">No graph available</h2>
          <p>Launch the multipatient random walk first.</p>
          <button
            type="button"
            className="mml-button"
            onClick={() => navigate("/multiplex/multipatient")}
          >
            Back to parameters
          </button>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="mml-container">
        <h2 className="mml-title">Generated graphs</h2>

        <ul className="mml-list">
          {graphList.map((graph, index) => {
            const graphTitle = graph?.layout?.title?.text || `Graph ${index + 1}`;

            return (
              <li
                key={index}
                className="mml-graph-line"
              >
                <span>{graphTitle}</span>
                <div className="mml-graph-metrics">
                  <p className="mml-graph-data">
                    Number of Nodes: {extractMetricValue(graph?.data, "• number of nodes : ")}
                  </p>
                  <p className="mml-graph-data">
                    Number of Edges: {extractMetricValue(graph?.data, "• number of edges : ")}
                  </p>
                </div>
                <button
                  type="button"
                  className="mml-button"
                  onClick={() => openGraphInNewTab(graph, index)}
                >
                  Open
                </button>
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}

export default MultiplexMultipatientLIST;
