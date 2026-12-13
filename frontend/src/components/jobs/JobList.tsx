"use client";

import { useEffect, useState } from "react";

import { useRouter } from "next/navigation";

import { getJobs } from "@/api/jobs";

import { Job } from "@/types/job";

import { useContent } from "@/hooks/content";

import JobCard from "./JobCard";

import JobDetails from "./JobDetails";

import Loader from "../ui/Loader";

import { routes } from "@/routes/routes";

import { setErrorState } from "@/lib/api-error";
import { Button } from "@/features/ui";

import { ErrorMessage } from "@/constants/messages";

import "@/styles/shared/_jobs-layout.scss";

export default function JobList() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJob, setSelectedJob] = useState<Job | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState(1);
  const [total, setTotal] = useState(0);

  const pageSize = 20;
  const totalPages = Math.ceil(total / pageSize);

  const router = useRouter();

  const { content, loading: isContentLoading } = useContent();

  useEffect(() => {
    let active = true;
    const offset = (currentPage - 1) * pageSize;

    getJobs(pageSize, offset)
      .then((response) => {
        if (!active) {
          return;
        }

        setJobs(response.data.items);
        setTotal(response.data.total);
      })
      .catch((error) => {
        if (!active) {
          return;
        }

        console.error("Failed to load jobs:", error);

        setErrorState({
          title: ErrorMessage.JOBS_LOAD_TITLE,
          message: ErrorMessage.JOBS_LOAD_DESCRIPTION,
        });

        router.push(routes.error);
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [currentPage, router]);

  if (isContentLoading || !content) {
    return null;
  }

  const jobsContent = content.jobspage;
  const loader = content.loaderpage;

  return (
    <main className="jobs-section" aria-labelledby="jobs-title">
      <div className="jobs-header">
        <h1 id="jobs-title">{jobsContent.title}</h1>
        <p>{jobsContent.subtitle}</p>
      </div>

      <div className="jobs-container">
        <h2 className="jobs-container-title">{jobsContent.containerTitle}</h2>

        <div className="jobs-list" aria-busy={isLoading} aria-live="polite">
          {isLoading && (
            <div className="jobs-list-loader">
              <Loader text={loader.loadingTextJobs} />
            </div>
          )}

          {!isLoading &&
            jobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                onClick={() => setSelectedJob(job)}
              />
            ))}
        </div>

        <nav className="jobs-pagination" aria-label="Jobs pagination">
          <Button
            type="button"
            disabled={currentPage === 1 || isLoading}
            onClick={() => {
              setIsLoading(true);
              setCurrentPage((page) => page - 1);
            }}
          >
            {jobsContent.previousButton}
          </Button>

          <span aria-live="polite">
            {jobsContent.pageLabel} {currentPage} {jobsContent.ofLabel}{" "}
            {totalPages}
          </span>

          <Button
            type="button"
            disabled={currentPage === totalPages || isLoading}
            onClick={() => {
              setIsLoading(true);
              setCurrentPage((page) => page + 1);
            }}
          >
            {jobsContent.nextButton}
          </Button>
        </nav>
      </div>

      {selectedJob && (
        <JobDetails job={selectedJob} onClose={() => setSelectedJob(null)} />
      )}
    </main>
  );
}
