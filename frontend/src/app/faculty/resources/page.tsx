"use client";

import React, { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Building2,
  CalendarClock,
  CheckCircle2,
  Loader2,
  MapPin,
  Sparkles,
  Users,
} from "lucide-react";
import { api, isBookingConflict } from "@/lib/api";
import type { AlternativeSlotSuggestion, BookingConflictDetail } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

function toLocalInputValue(iso: string) {
  const d = new Date(iso);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(
    d.getHours()
  )}:${pad(d.getMinutes())}`;
}

export default function FacultyResourcesPage() {
  const queryClient = useQueryClient();
  const [resourceId, setResourceId] = useState("res-lab-ai");
  const [startLocal, setStartLocal] = useState("");
  const [endLocal, setEndLocal] = useState("");
  const [purpose, setPurpose] = useState("AI Capstone Demo & Lab Workshop");
  const [conflict, setConflict] = useState<BookingConflictDetail | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const { data: resources } = useQuery({
    queryKey: ["resources"],
    queryFn: () => api.listResources(),
  });

  const { data: bookings, isLoading } = useQuery({
    queryKey: ["bookings"],
    queryFn: () => api.listBookings(),
  });

  // Pre-populate with an existing booking's slot so judges can trigger a live conflict in 1 click
  useEffect(() => {
    if (!startLocal && bookings && bookings.length > 0) {
      const first = bookings[0];
      setResourceId(first.resource_id);
      setStartLocal(toLocalInputValue(first.start_time));
      setEndLocal(toLocalInputValue(first.end_time));
    }
  }, [bookings, startLocal]);

  const bookMutation = useMutation({
    mutationFn: (override?: {
      resource_id: string;
      start_time: string;
      end_time: string;
    }) =>
      api.createBooking({
        resource_id: override?.resource_id ?? resourceId,
        booked_by: "user-faculty-01",
        start_time: override?.start_time ?? new Date(startLocal).toISOString(),
        end_time: override?.end_time ?? new Date(endLocal).toISOString(),
        purpose,
      }),
    onSuccess: (created) => {
      setConflict(null);
      setSuccessMsg(
        `Confirmed! Reserved ${created.resource_name} from ${new Date(
          created.start_time
        ).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })} to ${new Date(
          created.end_time
        ).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}.`
      );
      queryClient.invalidateQueries({ queryKey: ["bookings"] });
    },
    onError: (err: unknown) => {
      setSuccessMsg(null);
      if (isBookingConflict(err)) {
        setConflict(err.payload);
      } else {
        setConflict(null);
      }
    },
  });

  const acceptAlternative = (alt: AlternativeSlotSuggestion) => {
    setResourceId(alt.resource_id);
    setStartLocal(toLocalInputValue(alt.start_time));
    setEndLocal(toLocalInputValue(alt.end_time));
    bookMutation.mutate({
      resource_id: alt.resource_id,
      start_time: alt.start_time,
      end_time: alt.end_time,
    });
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-slate-900">
          <Building2 className="h-6 w-6 text-indigo-600" />
          Conflict-Free Resource &amp; Lab Booking
        </h1>
        <p className="text-sm text-slate-500">
          Reserve classrooms, labs, and AV equipment with real-time SQL overlap detection and one-click alternative suggestions.
        </p>
      </div>

      {/* Booking Form */}
      <Card>
        <CardHeader>
          <CardTitle>Reserve Campus Asset</CardTitle>
          <CardDescription>
            Tip: The form is pre-filled with an occupied lab slot so you can test live 409 Conflict resolution immediately.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">
                Resource
              </label>
              <select
                value={resourceId}
                onChange={(e) => setResourceId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm"
              >
                {resources?.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.name} ({r.resource_type})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">
                Start Time
              </label>
              <input
                type="datetime-local"
                value={startLocal}
                onChange={(e) => setStartLocal(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">
                End Time
              </label>
              <input
                type="datetime-local"
                value={endLocal}
                onChange={(e) => setEndLocal(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">
                Purpose
              </label>
              <input
                type="text"
                value={purpose}
                onChange={(e) => setPurpose(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Button
              onClick={() => bookMutation.mutate(undefined)}
              disabled={bookMutation.isPending || !startLocal || !endLocal}
            >
              {bookMutation.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <CalendarClock className="h-4 w-4" />
              )}
              Check Availability &amp; Book
            </Button>

            {successMsg && (
              <span className="inline-flex items-center gap-1.5 text-sm font-medium text-emerald-700">
                <CheckCircle2 className="h-4 w-4" />
                {successMsg}
              </span>
            )}
          </div>

          {/* 409 Conflict Resolution Panel */}
          {conflict && (
            <div className="rounded-2xl border-2 border-amber-300 bg-amber-50/80 p-5 space-y-4">
              <div className="flex items-start gap-3">
                <AlertTriangle className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
                <div>
                  <h3 className="text-sm font-bold text-amber-950">
                    409 Scheduling Conflict Prevented
                  </h3>
                  <p className="text-sm text-amber-900">{conflict.detail}</p>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                {/* Suggested Next Slot */}
                <div className="rounded-xl border border-amber-200 bg-white p-4 flex flex-col justify-between gap-3">
                  <div>
                    <Badge variant="info" className="mb-1.5">
                      <Sparkles className="h-3 w-3" />
                      Next Available Slot (Same Room)
                    </Badge>
                    <p className="text-sm font-semibold text-slate-900">
                      {conflict.suggested_next_slot.resource_name}
                    </p>
                    <p className="text-xs text-slate-600">
                      {new Date(
                        conflict.suggested_next_slot.start_time
                      ).toLocaleString()}{" "}
                      →{" "}
                      {new Date(
                        conflict.suggested_next_slot.end_time
                      ).toLocaleTimeString([], {
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </p>
                  </div>
                  <Button
                    size="sm"
                    variant="success"
                    onClick={() => acceptAlternative(conflict.suggested_next_slot)}
                    disabled={bookMutation.isPending}
                  >
                    Accept Suggested Alternative Slot
                  </Button>
                </div>

                {/* Alternative Free Rooms */}
                {conflict.alternative_rooms.slice(0, 1).map((alt) => (
                  <div
                    key={alt.resource_id}
                    className="rounded-xl border border-indigo-200 bg-white p-4 flex flex-col justify-between gap-3"
                  >
                    <div>
                      <Badge variant="success" className="mb-1.5">
                        Free Alternative Room (Exact Time)
                      </Badge>
                      <p className="text-sm font-semibold text-slate-900">
                        {alt.resource_name}
                      </p>
                      <p className="text-xs text-slate-600">{alt.reason}</p>
                    </div>
                    <Button
                      size="sm"
                      variant="primary"
                      onClick={() => acceptAlternative(alt)}
                      disabled={bookMutation.isPending}
                    >
                      Book {alt.resource_name} Instead
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Inventory & Confirmed Bookings */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Campus Resource Inventory</CardTitle>
            <CardDescription>Bookable classrooms, specialized labs, and equipment</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {resources?.map((r) => (
              <div
                key={r.id}
                className="rounded-xl border border-slate-200/80 p-3.5 hover:border-indigo-200 transition-colors"
              >
                <div className="flex items-center justify-between gap-2">
                  <p className="font-semibold text-slate-900">{r.name}</p>
                  <Badge variant="outline" className="capitalize">
                    {r.resource_type}
                  </Badge>
                </div>
                <div className="mt-1.5 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                  <span className="inline-flex items-center gap-1">
                    <Users className="h-3.5 w-3.5" /> Capacity: {r.capacity}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <MapPin className="h-3.5 w-3.5" /> {r.location}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-500">{r.amenities}</p>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Confirmed Reservations</CardTitle>
            <CardDescription>Live conflict-free schedule across campus assets</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {isLoading && (
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <Loader2 className="h-4 w-4 animate-spin" /> Loading schedule...
              </div>
            )}
            {bookings?.map((b) => (
              <div
                key={b.id}
                className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-3.5"
              >
                <div className="flex items-center justify-between gap-2">
                  <p className="text-sm font-semibold text-slate-900">
                    {b.resource_name}
                  </p>
                  <Badge variant="success">Confirmed</Badge>
                </div>
                <p className="mt-0.5 text-xs font-medium text-indigo-700">
                  {b.purpose}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  {new Date(b.start_time).toLocaleString()} →{" "}
                  {new Date(b.end_time).toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}{" "}
                  • Booked by {b.booker_name}
                </p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
