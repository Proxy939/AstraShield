import * as React from "react"
import MissionControlDashboard from "./screens/01-mission-control-dashboard"
import FoundationConfiguration from "./screens/02-foundation-configuration"
import DataIngestionCuration from "./screens/03-data-ingestion-curation"
import OrbitPropagation from "./screens/04-orbit-propagation"
import ConjunctionDetection from "./screens/05-conjunction-detection"
import MLCollisionRiskPrediction from "./screens/06-ml-collision-risk-prediction"
import AgenticManeuverPlanner from "./screens/07-agentic-maneuver-planner"
import BackendRealtimeMonitor from "./screens/08-backend-realtime-monitor"
import CollisionImpactSimulation from "./screens/09-collision-impact-simulation"
import SDRGroundStationMonitor from "./screens/10-sdr-ground-station-monitor"
import IntegrationDemoDashboard from "./screens/11-integration-demo-dashboard"
import { DemoOverlay } from "./components/mission/DemoOverlay"

export default function App() {
  const [currentHash, setCurrentHash] = React.useState(() => window.location.hash || "#dashboard")

  React.useEffect(() => {
    const handleHashChange = () => {
      setCurrentHash(window.location.hash || "#dashboard")
    }
    window.addEventListener("hashchange", handleHashChange)
    // If hash is empty, set it to #dashboard initially
    if (!window.location.hash) {
      window.location.hash = "#dashboard"
    }
    return () => window.removeEventListener("hashchange", handleHashChange)
  }, [])

  const screen = (() => {
    switch (currentHash) {
    case "#dashboard":
      return <MissionControlDashboard />
    case "#phase-1":
      return <FoundationConfiguration />
    case "#phase-2":
      return <DataIngestionCuration />
    case "#phase-3":
      return <OrbitPropagation />
    case "#phase-4":
      return <ConjunctionDetection />
    case "#phase-5":
      return <MLCollisionRiskPrediction />
    case "#phase-6":
      return <AgenticManeuverPlanner />
    case "#phase-7":
      return <BackendRealtimeMonitor />
    case "#phase-8":
      return <CollisionImpactSimulation />
    case "#phase-9":
      return <SDRGroundStationMonitor />
    case "#phase-10":
      return <IntegrationDemoDashboard />
    default:
      return <MissionControlDashboard />
    }
  })()

  return (
    <>
      {screen}
      <DemoOverlay />
    </>
  )
}
