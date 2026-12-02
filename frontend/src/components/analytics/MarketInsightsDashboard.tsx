"use client";

import { useEffect, useState } from "react";

import { getMarketInsights } from "@/api/analytics";
import Loader from "@/components/ui/Loader";
import { useAuth } from "@/context/AuthContext";
import { useContent } from "@/hooks/content";
import "@/styles/components/analytics/_market-insights.scss";
import type { MarketInsightsData } from "@/types/analytics";

function formatContent(
  template: string,
  values: Record<string, string | number>,
): string {
  return template.replace(/\{\{(\w+)\}\}/g, (_, key: string) =>
    String(values[key] ?? ""),
  );
}

export default function MarketInsightsDashboard() {
  const [data, setData] = useState<MarketInsightsData | null>(null);
  const [selectedField, setSelectedField] = useState<string>("All");
  const [remoteOnly, setRemoteOnly] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const { user, loading: authLoading } = useAuth();
  const { content, loading: contentLoading } = useContent();
  const marketInsightsDashboardContent = content?.marketinsightspage;
  const loadErrorMessage = marketInsightsDashboardContent?.loadError;

  useEffect(() => {
    if (authLoading || contentLoading || !loadErrorMessage) {
      return;
    }

    let active = true;
    setLoading(true);
    setError(null);

    getMarketInsights({
      field: selectedField,
      remoteOnly,
      userId: user?.id,
    })
      .then((response) => {
        if (!active) {
          return;
        }

        if (!response.success || !response.data) {
          throw new Error(response.message || loadErrorMessage);
        }

        setData(response.data);
        setLoading(false);
      })
      .catch((err: Error) => {
        if (!active) {
          return;
        }

        setError(err.message);
        setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [
    selectedField,
    remoteOnly,
    user?.id,
    authLoading,
    contentLoading,
    loadErrorMessage,
  ]);

  if (contentLoading || !marketInsightsDashboardContent) {
    return null;
  }

  if ((loading || authLoading) && !data) {
    return <Loader text={marketInsightsDashboardContent.loading} />;
  }

  const maxFieldCount = data?.by_field?.[0]?.count || 1;
  const maxSkillCount = data?.top_skills?.[0]?.count || 1;
  const maxMissingCount = data?.top_missing_skills?.[0]?.missing_count || 1;
  const maxPersonalMissingCount =
    data?.personal?.top_personal_missing_skills?.[0]?.missing_in_matches || 1;

  return (
    <main className="analytics-page">
      <header className="analytics-header">
        <div>
          <p className="analytics-eyebrow">
            {marketInsightsDashboardContent.eyebrow}
          </p>
          <h1>{marketInsightsDashboardContent.title}</h1>
          <p className="analytics-subtitle">
            {marketInsightsDashboardContent.subtitle}
          </p>
        </div>

        <div className="analytics-filters">
          <select
            value={selectedField}
            onChange={(e) => setSelectedField(e.target.value)}
            aria-label={marketInsightsDashboardContent.filterByField}
            className="analytics-select"
          >
            <option value="All">
              {marketInsightsDashboardContent.allFields}
            </option>
            {data?.available_fields.map((field) => (
              <option key={field} value={field}>
                {field}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={() => setRemoteOnly((prev) => !prev)}
            className={`analytics-toggle-button ${remoteOnly ? "is-active" : ""}`}
          >
            {remoteOnly
              ? marketInsightsDashboardContent.remoteOnlyOn
              : marketInsightsDashboardContent.remoteOnly}
          </button>
        </div>
      </header>

      {error && <div className="analytics-error">{error}</div>}

      {data && (
        <div className="analytics-content">
          {data.personal ? (
            <section
              className="analytics-personal-section"
              aria-label={
                marketInsightsDashboardContent.personalSectionAriaLabel
              }
            >
              <div className="analytics-personal-header">
                <div>
                  <span className="analytics-eyebrow">
                    {marketInsightsDashboardContent.cvVsMarketBenchmark}
                  </span>
                  <h2>
                    {marketInsightsDashboardContent.personalTelemetry}
                    {data.personal.cv_filename
                      ? ` • ${data.personal.cv_filename}`
                      : ""}
                  </h2>
                </div>

                <span className="analytics-badge">
                  {formatContent(
                    marketInsightsDashboardContent.extractedSkills,
                    { count: data.personal.user_skills_count },
                  )}
                </span>
              </div>

              <div className="analytics-personal-kpis">
                <div className="analytics-kpi-card is-personal">
                  <span>
                    {marketInsightsDashboardContent.yourAvgMatchScore}
                  </span>
                  <strong>
                    {data.personal.personal_avg_score !== null
                      ? `${data.personal.personal_avg_score}%`
                      : marketInsightsDashboardContent.notAvailable}
                  </strong>
                  {data.match_summary?.avg_score !== null &&
                    data.match_summary?.avg_score !== undefined && (
                      <small>
                        {formatContent(
                          marketInsightsDashboardContent.marketAverage,
                          { score: data.match_summary.avg_score },
                        )}
                      </small>
                    )}
                </div>

                <div className="analytics-kpi-card is-personal">
                  <span>
                    {marketInsightsDashboardContent.experienceVsMarket}
                  </span>
                  <strong>
                    {data.personal.user_experience_years !== null
                      ? `${data.personal.user_experience_years} ${marketInsightsDashboardContent.yearsUnit}`
                      : marketInsightsDashboardContent.notAvailable}
                  </strong>
                  {data.personal.experience_delta_years !== null && (
                    <small>
                      {formatContent(
                        marketInsightsDashboardContent.yearsVsMarketAverage,
                        {
                          delta:
                            data.personal.experience_delta_years >= 0
                              ? `+${data.personal.experience_delta_years}`
                              : `${data.personal.experience_delta_years}`,
                        },
                      )}
                    </small>
                  )}
                </div>

                <div className="analytics-kpi-card is-personal">
                  <span>{marketInsightsDashboardContent.highFitRoles}</span>
                  <strong>{data.personal.personal_high_match_rate_pct}%</strong>
                  <small>
                    {formatContent(
                      marketInsightsDashboardContent.personalMatches,
                      {
                        count:
                          data.personal.total_personal_matches.toLocaleString(),
                      },
                    )}
                  </small>
                </div>
              </div>

              <div className="analytics-grid">
                <div className="analytics-card">
                  <h2>{marketInsightsDashboardContent.yourTopSkillGaps}</h2>
                  {data.personal.top_personal_missing_skills.length === 0 ? (
                    <p className="analytics-empty-text">
                      {marketInsightsDashboardContent.noRecurringSkillGaps}
                    </p>
                  ) : (
                    <div className="analytics-list">
                      {data.personal.top_personal_missing_skills.map((gap) => {
                        const widthPct = Math.max(
                          8,
                          Math.round(
                            (gap.missing_in_matches / maxPersonalMissingCount) *
                              100,
                          ),
                        );

                        return (
                          <div key={gap.skill} className="analytics-bar-row">
                            <div className="analytics-bar-meta">
                              <span>{gap.skill}</span>
                              <span>
                                {formatContent(
                                  marketInsightsDashboardContent.missingSkillDemand,
                                  {
                                    count: gap.missing_in_matches,
                                    demand: gap.demand_pct,
                                  },
                                )}
                              </span>
                            </div>
                            <div className="analytics-bar-track">
                              <div
                                className="analytics-bar-fill is-missing"
                                style={{ width: `${widthPct}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>

                <div className="analytics-card">
                  <h2>
                    {marketInsightsDashboardContent.yourStrongestMatchingFields}
                  </h2>
                  {data.personal.strongest_matching_fields.length === 0 ? (
                    <p className="analytics-empty-text">
                      {marketInsightsDashboardContent.noMatchingFields}
                    </p>
                  ) : (
                    <div className="analytics-list">
                      {data.personal.strongest_matching_fields.map((item) => (
                        <div key={item.field} className="analytics-bar-row">
                          <div className="analytics-bar-meta">
                            <span>{item.field}</span>
                            <span>
                              {item.count.toLocaleString()} ({item.pct}%)
                            </span>
                          </div>
                          <div className="analytics-bar-track">
                            <div
                              className="analytics-bar-fill is-experience"
                              style={{ width: `${Math.max(4, item.pct)}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </section>
          ) : (
            <div className="analytics-snapshot">
              <strong>{marketInsightsDashboardContent.personalInsights}</strong>{" "}
              {user
                ? marketInsightsDashboardContent.uploadCvPrompt
                : marketInsightsDashboardContent.signInUploadCvPrompt}
            </div>
          )}

          <section
            className="analytics-kpis"
            aria-label={marketInsightsDashboardContent.keyPerformanceIndicators}
          >
            <div className="analytics-kpi-card">
              <span>{marketInsightsDashboardContent.totalJobs}</span>
              <strong>{data.kpis.total_jobs.toLocaleString()}</strong>
            </div>

            <div className="analytics-kpi-card">
              <span>{marketInsightsDashboardContent.avgMinExperience}</span>
              <strong>
                {data.kpis.avg_min_experience !== null
                  ? `${data.kpis.avg_min_experience} ${marketInsightsDashboardContent.yearsUnit}`
                  : marketInsightsDashboardContent.notAvailable}
              </strong>
            </div>

            <div className="analytics-kpi-card">
              <span>{marketInsightsDashboardContent.remoteShare}</span>
              <strong>{data.kpis.remote_share_pct}%</strong>
              <small>
                {formatContent(marketInsightsDashboardContent.remoteRoles, {
                  count: data.kpis.remote_jobs.toLocaleString(),
                })}
              </small>
            </div>

            <div className="analytics-kpi-card">
              <span>{marketInsightsDashboardContent.leadingField}</span>
              <strong>
                {data.kpis.top_field ||
                  marketInsightsDashboardContent.notAvailable}
              </strong>
            </div>
          </section>

          <div className="analytics-snapshot">
            <strong>{marketInsightsDashboardContent.snapshot}</strong>{" "}
            {selectedField === "All"
              ? marketInsightsDashboardContent.acrossAllIndexedRoles
              : formatContent(marketInsightsDashboardContent.withinField, {
                  field: selectedField,
                })}
            , {marketInsightsDashboardContent.thereAre}{" "}
            <strong>{data.kpis.total_jobs.toLocaleString()}</strong>{" "}
            {marketInsightsDashboardContent.jobs}
            {data.kpis.avg_min_experience !== null && (
              <>
                {" "}
                {marketInsightsDashboardContent.withAverageMinimumOf}{" "}
                <strong>
                  {data.kpis.avg_min_experience}{" "}
                  {marketInsightsDashboardContent.yearsUnit}
                </strong>{" "}
                {marketInsightsDashboardContent.experience}
              </>
            )}
            {data.top_skills[0] && (
              <>
                . {marketInsightsDashboardContent.topSkillTag}{" "}
                <strong>{data.top_skills[0].skill}</strong>
              </>
            )}
            .
          </div>

          <section className="analytics-grid">
            <div className="analytics-card">
              <h2>{marketInsightsDashboardContent.demandByField}</h2>
              {data.by_field.length === 0 ? (
                <p className="analytics-empty-text">
                  {marketInsightsDashboardContent.noJobsCurrentFilter}
                </p>
              ) : (
                <div className="analytics-list">
                  {data.by_field.map((item) => {
                    const barWidth = Math.max(
                      4,
                      Math.round((item.count / maxFieldCount) * 100),
                    );
                    return (
                      <div key={item.field} className="analytics-bar-row">
                        <div className="analytics-bar-meta">
                          <span>{item.field}</span>
                          <span>
                            {item.count.toLocaleString()} ({item.pct}%)
                          </span>
                        </div>
                        <div className="analytics-bar-track">
                          <div
                            className="analytics-bar-fill is-field"
                            style={{ width: `${barWidth}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="analytics-card">
              <h2>{marketInsightsDashboardContent.experienceTiers}</h2>
              {data.by_experience.length === 0 ? (
                <p className="analytics-empty-text">
                  {marketInsightsDashboardContent.noExperienceData}
                </p>
              ) : (
                <div className="analytics-list">
                  {data.by_experience.map((exp) => (
                    <div key={exp.tier} className="analytics-bar-row">
                      <div className="analytics-bar-meta">
                        <span>{exp.tier}</span>
                        <span>
                          {exp.count.toLocaleString()} ({exp.pct}%)
                        </span>
                      </div>
                      <div className="analytics-bar-track">
                        <div
                          className="analytics-bar-fill is-experience"
                          style={{ width: `${Math.max(2, exp.pct)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>

          <section className="analytics-grid">
            <div className="analytics-card">
              <h2>{marketInsightsDashboardContent.topRequiredSkills}</h2>
              {data.top_skills.length === 0 ? (
                <p className="analytics-empty-text">
                  {marketInsightsDashboardContent.noSkillTags}
                </p>
              ) : (
                <div className="analytics-list">
                  {data.top_skills.map((sk) => {
                    const barWidth = Math.max(
                      5,
                      Math.round((sk.count / maxSkillCount) * 100),
                    );
                    return (
                      <div key={sk.skill} className="analytics-bar-row">
                        <div className="analytics-bar-meta">
                          <span>{sk.skill}</span>
                          <span>
                            {sk.count.toLocaleString()} ({sk.pct}%)
                          </span>
                        </div>
                        <div className="analytics-bar-track">
                          <div
                            className="analytics-bar-fill is-skill"
                            style={{ width: `${barWidth}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="analytics-card">
              <div className="analytics-card-header">
                <h2>{marketInsightsDashboardContent.cvSkillGaps}</h2>
                {data.match_summary && data.match_summary.total_matches > 0 && (
                  <span className="analytics-badge">
                    {formatContent(
                      marketInsightsDashboardContent.matchSummary,
                      {
                        count: data.match_summary.total_matches,
                        score: data.match_summary.avg_score || "",
                      },
                    )}
                  </span>
                )}
              </div>

              {data.top_missing_skills.length === 0 ? (
                <p className="analytics-empty-text">
                  {marketInsightsDashboardContent.runCvMatches}
                </p>
              ) : (
                <div className="analytics-list">
                  {data.top_missing_skills.map((item) => {
                    const barWidth = Math.max(
                      8,
                      Math.round((item.missing_count / maxMissingCount) * 100),
                    );
                    return (
                      <div key={item.skill} className="analytics-bar-row">
                        <div className="analytics-bar-meta">
                          <span>{item.skill}</span>
                          <span>
                            {formatContent(
                              marketInsightsDashboardContent.missingIn,
                              { count: item.missing_count },
                            )}
                          </span>
                        </div>
                        <div className="analytics-bar-track">
                          <div
                            className="analytics-bar-fill is-missing"
                            style={{ width: `${barWidth}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </section>
        </div>
      )}
    </main>
  );
}
