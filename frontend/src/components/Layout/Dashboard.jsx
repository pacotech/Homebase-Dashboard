import WeatherWidget from '../Weather/WeatherWidget';
import NewsPanel from '../News/NewsPanel';
import FinancePanel from '../Finance/FinancePanel';
import UnrestMonitor from '../Unrest/UnrestMonitor';

export default function Dashboard() {
  return (
    <>
      <WeatherWidget />
      <NewsPanel />
      <FinancePanel />
      <UnrestMonitor />
    </>
  );
}
