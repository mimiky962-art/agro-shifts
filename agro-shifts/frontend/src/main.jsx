import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const params = new URLSearchParams(location.search);
const shiftId = params.get("shift");
params.delete("shift");
const filterParams = new URLSearchParams(
  [...params].filter(([, value]) => value.trim() !== ""),
);
const catalogUrl = filterParams.size ? `/?${filterParams}` : "/";
const timeZone = "Europe/Moscow";
const dateFormatter = new Intl.DateTimeFormat("ru-RU", {
  weekday: "short", day: "numeric", month: "long", timeZone,
});
const timeFormatter = new Intl.DateTimeFormat("ru-RU", {
  hour: "2-digit", minute: "2-digit", timeZone,
});
const payFormatter = new Intl.NumberFormat("ru-RU");
const plural = new Intl.PluralRules("ru-RU");

function placeLabel(places) {
  const word = { one: "место", few: "места", many: "мест" }[plural.select(places)];
  return `${places} ${word ?? "мест"}`;
}

function dateLabel(start) {
  const date = dateFormatter.format(new Date(start));
  return date.charAt(0).toUpperCase() + date.slice(1);
}

function shiftHours(shift) {
  const start = new Date(shift.starts_at);
  const end = new Date(shift.ends_at);
  const startTime = timeFormatter.format(start);
  const endTime = timeFormatter.format(end);
  if (dateFormatter.format(start) !== dateFormatter.format(end)) {
    return `${startTime} - ${dateLabel(end)}, ${endTime}`;
  }
  return `${startTime}-${endTime}`;
}

function shiftUrl(id) {
  const query = new URLSearchParams(filterParams);
  query.set("shift", id);
  return `/?${query}`;
}

function useData(endpoint) {
  const [result, setResult] = useState({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch(endpoint, { signal: controller.signal });
        if (response.status === 404) {
          setResult({ status: "missing" });
          return;
        }
        if (!response.ok) throw new Error("Запрос завершился ошибкой");
        setResult({ status: "ready", data: await response.json() });
      } catch {
        if (!controller.signal.aborted) setResult({ status: "error" });
      }
    }
    load();
    return () => controller.abort();
  }, [endpoint]);

  return result;
}

function Filters({ data }) {
  return (
    <form className="filters" action="/" method="get" aria-label="Поиск смен">
      <label className="search-field">
        Вакансия или хозяйство
        <input name="q" type="search" defaultValue={params.get("q") || ""}
          placeholder="Например, сортировка овощей" />
      </label>
      <label>
        Населённый пункт
        <select name="locality" defaultValue={params.get("locality") || ""}>
          <option value="">Все населённые пункты</option>
          {data.localities.map((locality) => <option key={locality}>{locality}</option>)}
        </select>
      </label>
      <label>
        Вид работы
        <select name="type" defaultValue={params.get("type") || ""}>
          <option value="">Все виды работ</option>
          {data.types.map((type) => <option key={type}>{type}</option>)}
        </select>
      </label>
      <label>
        Дата смены
        <input name="date" type="date" defaultValue={params.get("date") || ""} />
      </label>
      <button type="submit">Найти смены</button>
    </form>
  );
}

function ShiftCard({ shift }) {
  return (
    <article className="shift-card">
      <div className="card-kicker">{shift.work_type}</div>
      <h3><a href={shiftUrl(shift.id)}>{shift.title}</a></h3>
      <p className="company">{shift.company}, {shift.locality}</p>
      <p className="schedule"><strong>{dateLabel(shift.starts_at)}</strong><span>{shiftHours(shift)}</span></p>
      <div className="card-bottom">
        <p className="pay"><strong>{payFormatter.format(shift.pay)} ₽</strong> за смену</p>
        <span className="places">{placeLabel(shift.places)}</span>
      </div>
    </article>
  );
}

function RequestStatus({ status }) {
  if (status === "loading") return <p className="notice" role="status">Загружаем смены…</p>;
  if (status === "missing") return <p className="notice">Эта смена недоступна.</p>;
  return <p className="notice" role="alert">Смены не загрузились. <a href={location.href}>Обновить страницу</a></p>;
}

function Catalog() {
  const result = useData(`/api/shifts/?${filterParams}`);
  const data = result.data;

  return (
    <>
      <section className="hero">
        <div className="eyebrow">Работа в сельском хозяйстве</div>
        <h1>Найдите свою смену</h1>
        <p>Выберите работу по месту и дате. В карточке указаны график, оплата и количество мест.</p>
      </section>
      {data && <Filters data={data} />}
      <section aria-labelledby="catalog-heading">
        <div className="section-heading">
          <div>
            <h2 id="catalog-heading">Доступные смены</h2>
            {data && <p>Найдено: {data.shifts.length}</p>}
          </div>
          {filterParams.size > 0 && <a className="reset" href="/">Сбросить фильтры</a>}
        </div>
        {!data && <RequestStatus status={result.status} />}
        {data?.shifts.length === 0 && <p className="notice">Подходящих смен нет.</p>}
        {data?.shifts.length > 0 && (
          <div className="catalog-grid">
            {data.shifts.map((shift) => <ShiftCard key={shift.id} shift={shift} />)}
          </div>
        )}
      </section>
    </>
  );
}

function ShiftDetail() {
  const endpoint = /^\d+$/.test(shiftId) ? `/api/shifts/${shiftId}/` : "/api/shifts/0/";
  const result = useData(endpoint);
  const shift = result.data;
  return (
    <>
      <a className="back" href={catalogUrl}>К списку смен</a>
      {!shift ? <RequestStatus status={result.status} /> : (
        <>
          <section className="hero detail-hero">
            <div className="eyebrow">{shift.work_type}</div>
            <h1>{shift.title}</h1>
            <p>{shift.company}, {shift.locality}</p>
          </section>
          <div className="detail-grid">
            <section className="detail-panel">
              <h2>Задачи на смену</h2>
              <p>{shift.description}</p>
              {shift.requirements && <><h2>Требования</h2><p>{shift.requirements}</p></>}
              <h2>Адрес</h2>
              <p>{shift.locality}, {shift.address}</p>
            </section>
            <aside className="detail-panel conditions" aria-labelledby="conditions-heading">
              <h2 id="conditions-heading">Условия смены</h2>
              <dl>
                <dt>Когда</dt><dd>{dateLabel(shift.starts_at)}, {shiftHours(shift)}</dd>
                <dt>Оплата</dt><dd className="detail-pay">{payFormatter.format(shift.pay)} ₽</dd>
                <dt>Свободно</dt><dd>{placeLabel(shift.places)}</dd>
              </dl>
            </aside>
          </div>
        </>
      )}
    </>
  );
}

function App() {
  return (
    <>
      <header className="topbar">
        <div className="frame nav">
          <a className="brand" href="/">АгроСмены</a>
          <a className="nav-link" href="/">Каталог смен</a>
        </div>
      </header>
      <main className="frame">{shiftId === null ? <Catalog /> : <ShiftDetail />}</main>
      <footer className="frame footer">Учебный проект. В каталоге используются демонстрационные данные.</footer>
    </>
  );
}

createRoot(document.getElementById("root")).render(<App />);
