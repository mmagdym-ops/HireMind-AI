import { motion } from "framer-motion";
import { Activity, Sparkles, Users } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useHealth } from "@/hooks/useHealth";

const features = [
  {
    title: "Resume Parsing",
    description:
      "Extract structured candidate data from PDF and DOCX resumes with high accuracy.",
    icon: Sparkles,
  },
  {
    title: "Candidate Ranking",
    description:
      "Score and rank applicants against job requirements using AI-powered matching.",
    icon: Users,
  },
  {
    title: "Hiring Analytics",
    description:
      "Track pipeline metrics, source quality, and time-to-hire from a unified dashboard.",
    icon: Activity,
  },
];

export function HomePage() {
  const { data: health, isLoading, isError } = useHealth();

  return (
    <div className="space-y-10">
      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="space-y-4"
      >
        <p className="text-sm font-medium text-primary">AI Hiring Platform</p>
        <h1 className="max-w-2xl text-4xl font-bold tracking-tight">
          Screen resumes faster. Rank candidates smarter.
        </h1>
        <p className="max-w-2xl text-lg text-muted-foreground">
          Production-ready foundation for an AI-powered resume screening and
          candidate ranking SaaS platform.
        </p>
        <div className="flex flex-wrap gap-3">
          <Button size="lg">Get Started</Button>
          <Button size="lg" variant="outline">
            View Documentation
          </Button>
        </div>
      </motion.section>

      <Card>
        <CardHeader>
          <CardTitle>API Status</CardTitle>
          <CardDescription>Backend connectivity check</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading && (
            <p className="text-sm text-muted-foreground">Checking API...</p>
          )}
          {isError && (
            <p className="text-sm text-destructive">
              Unable to reach the API. Start the backend server to connect.
            </p>
          )}
          {health && (
            <dl className="grid gap-2 text-sm sm:grid-cols-3">
              <div>
                <dt className="text-muted-foreground">Status</dt>
                <dd className="font-medium capitalize">{health.status}</dd>
              </div>
              <div>
                <dt className="text-muted-foreground">Service</dt>
                <dd className="font-medium">{health.service}</dd>
              </div>
              <div>
                <dt className="text-muted-foreground">Version</dt>
                <dd className="font-medium">{health.version}</dd>
              </div>
            </dl>
          )}
        </CardContent>
      </Card>

      <section className="grid gap-6 md:grid-cols-3">
        {features.map((feature, index) => (
          <motion.div
            key={feature.title}
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: index * 0.08 }}
          >
            <Card className="h-full">
              <CardHeader>
                <feature.icon className="mb-2 h-8 w-8 text-primary" />
                <CardTitle>{feature.title}</CardTitle>
                <CardDescription>{feature.description}</CardDescription>
              </CardHeader>
            </Card>
          </motion.div>
        ))}
      </section>
    </div>
  );
}
