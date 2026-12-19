import { useState } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { Navbar } from './components/Navbar';
import { Language } from './i18n/translations';
import { BusAtlasPage } from './pages/BusAtlasPage';
import { CoveragePage } from './pages/CoveragePage';
import { DistrictAccessPage } from './pages/DistrictAccessPage';
import { ExplorePage } from './pages/ExplorePage';
import { FindConnectionPage } from './pages/FindConnectionPage';
import { MetroAtlasPage } from './pages/MetroAtlasPage';
import { OperatorsPage } from './pages/OperatorsPage';
import { RailAtlasPage } from './pages/RailAtlasPage';
import { SourcesPage } from './pages/SourcesPage';
import { VillageProfilePage } from './pages/VillageProfilePage';

export function App() {
  const [lang, setLang] = useState<Language>('en');

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-slate-50 text-slate-900">
        <Navbar lang={lang} setLang={setLang} />
        <main>
          <Routes>
            <Route path="/" element={<ExplorePage lang={lang} />} />
            <Route path="/explore/:entityType/:entityId" element={<ExplorePage lang={lang} />} />
            <Route path="/metro" element={<MetroAtlasPage />} />
            <Route path="/rail" element={<RailAtlasPage />} />
            <Route path="/bus" element={<BusAtlasPage />} />
            <Route path="/village/:id" element={<VillageProfilePage />} />
            <Route path="/districts" element={<DistrictAccessPage />} />
            <Route path="/district/:id" element={<DistrictAccessPage />} />
            <Route path="/connections" element={<FindConnectionPage />} />
            <Route path="/operators" element={<OperatorsPage />} />
            <Route path="/coverage" element={<CoveragePage />} />
            <Route path="/sources" element={<SourcesPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
