function EmptyState() {
  return (
    <section className="glass-card px-6 py-8 md:px-8">
      <div className="flex flex-col gap-3">
        <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-500">
          Results
        </p>
        <h2 className="text-2xl font-bold text-ink">Parsed output will appear here</h2>
        <p className="max-w-2xl text-sm leading-6 text-slate-600">
          Once a resume is uploaded, the app will show extracted candidate
          details along with a raw JSON preview that can be reused by later
          services.
        </p>
      </div>
    </section>
  );
}

function SummaryCard({ label, value }) {
  return (
    <div className="rounded-2xl bg-white px-4 py-4 ring-1 ring-slate-200">
      <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{label}</p>
      <p className="mt-2 break-words text-base font-semibold text-ink">
        {value || "Not found"}
      </p>
    </div>
  );
}

function Result({ result }) {
  if (!result) {
    return <EmptyState />;
  }

  return (
    <section className="grid gap-6 lg:grid-cols-[0.95fr_1.05fr]">
      <div className="glass-card px-6 py-8 md:px-8">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-500">
              Results
            </p>
            <h2 className="mt-2 text-2xl font-bold text-ink">
              Structured candidate profile
            </h2>
          </div>
          <span className="rounded-full bg-accent/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-accent">
            JSON Ready
          </span>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <SummaryCard label="Name" value={result.name} />
          <SummaryCard label="Email" value={result.email} />
          <SummaryCard label="Phone" value={result.phone} />
        </div>

        <div className="mt-6 grid gap-4">
          <div className="rounded-2xl bg-slate-50 px-5 py-4">
            <h3 className="text-sm font-bold uppercase tracking-[0.18em] text-slate-600">
              Summary
            </h3>
            <div className="mt-3 rounded-2xl bg-white px-4 py-4 ring-1 ring-slate-200">
              <p className="text-sm leading-7 text-slate-700">
                {result.summary || "No summary generated."}
              </p>
            </div>
          </div>

          <div className="rounded-2xl bg-slate-50 px-5 py-4">
            <h3 className="text-sm font-bold uppercase tracking-[0.18em] text-slate-600">
              Skills
            </h3>
            <div className="mt-3 flex flex-wrap gap-2">
              {result.skills?.length ? (
                result.skills.map((skill) => (
                  <span
                    key={skill}
                    className="rounded-full bg-white px-3 py-1.5 text-sm font-medium text-ink ring-1 ring-slate-200"
                  >
                    {skill}
                  </span>
                ))
              ) : (
                <p className="text-sm text-slate-500">No skills detected.</p>
              )}
            </div>
          </div>

          <div className="rounded-2xl bg-slate-50 px-5 py-4">
            <h3 className="text-sm font-bold uppercase tracking-[0.18em] text-slate-600">
              Education
            </h3>
            <div className="mt-3 space-y-3">
              {result.education?.length ? (
                result.education.map((item, index) => (
                  <article
                    key={`${item.institution}-${index}`}
                    className="rounded-2xl bg-white px-4 py-4 ring-1 ring-slate-200"
                  >
                    <p className="text-base font-semibold text-ink">
                      {item.degree || item.raw || "Education entry"}
                    </p>
                    <p className="mt-1 text-sm text-slate-600">
                      {item.institution || "Institution unavailable"}
                    </p>
                    <p className="mt-2 text-xs uppercase tracking-[0.18em] text-slate-500">
                      {item.year || "Year unavailable"}
                    </p>
                  </article>
                ))
              ) : (
                <p className="text-sm text-slate-500">
                  No education entries detected.
                </p>
              )}
            </div>
          </div>

          <div className="rounded-2xl bg-slate-50 px-5 py-4">
            <h3 className="text-sm font-bold uppercase tracking-[0.18em] text-slate-600">
              Experience
            </h3>
            <div className="mt-3 space-y-3">
              {result.experience?.length ? (
                result.experience.map((item, index) => (
                  <article
                    key={`${item.company}-${item.title}-${index}`}
                    className="rounded-2xl bg-white px-4 py-4 ring-1 ring-slate-200"
                  >
                    <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                      <div>
                        <p className="text-base font-semibold text-ink">
                          {item.title || "Role unavailable"}
                        </p>
                        <p className="text-sm text-slate-600">
                          {item.company || "Company unavailable"}
                        </p>
                      </div>
                      <span className="text-xs uppercase tracking-[0.18em] text-slate-500">
                        {item.duration || "Duration unavailable"}
                      </span>
                    </div>
                    {item.details?.length ? (
                      <ul className="mt-3 space-y-2 text-sm leading-6 text-slate-600">
                        {item.details.map((detail, detailIndex) => (
                          <li key={`${detailIndex}-${detail}`}>- {detail}</li>
                        ))}
                      </ul>
                    ) : null}
                  </article>
                ))
              ) : (
                <p className="text-sm text-slate-500">
                  No experience entries detected.
                </p>
              )}
            </div>
          </div>

          {result.projects?.length ? (
            <div className="rounded-2xl bg-slate-50 px-5 py-4">
              <h3 className="text-sm font-bold uppercase tracking-[0.18em] text-slate-600">
                Projects
              </h3>
              <div className="mt-3 space-y-3">
                {result.projects.map((item, index) => (
                  <article
                    key={`project-${index}`}
                    className="rounded-2xl bg-white px-4 py-4 ring-1 ring-slate-200"
                  >
                    <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                      <p className="text-base font-semibold text-ink">
                        {item.title || "Project"}
                      </p>
                      {item.year && (
                        <span className="text-xs uppercase tracking-[0.18em] text-slate-500">
                          {item.year}
                        </span>
                      )}
                    </div>
                    {item.details?.length ? (
                      <ul className="mt-3 space-y-2 text-sm leading-6 text-slate-600">
                        {item.details.map((detail, detailIndex) => (
                          <li key={`${detailIndex}-${detail}`}>- {detail}</li>
                        ))}
                      </ul>
                    ) : null}
                  </article>
                ))}
              </div>
            </div>
          ) : null}

          {result.certifications?.length ? (
            <div className="rounded-2xl bg-slate-50 px-5 py-4">
              <h3 className="text-sm font-bold uppercase tracking-[0.18em] text-slate-600">
                Certifications
              </h3>
              <div className="mt-3 space-y-2">
                {result.certifications.map((cert, index) => (
                  <div
                    key={`cert-${index}`}
                    className="rounded-2xl bg-white px-4 py-3 text-sm font-medium text-ink ring-1 ring-slate-200"
                  >
                    {cert}
                  </div>
                ))}
              </div>
            </div>
          ) : null}
        </div>
      </div>

      <div className="glass-card overflow-hidden">
        <div className="border-b border-slate-200 px-6 py-5 md:px-8">
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-500">
            JSON Preview
          </p>
          <h2 className="mt-2 text-2xl font-bold text-ink">API response payload</h2>
        </div>
        <pre className="overflow-x-auto px-6 py-6 text-sm leading-7 text-slate-700 md:px-8">
          {JSON.stringify(result, null, 2)}
        </pre>
      </div>
    </section>
  );
}

export default Result;
