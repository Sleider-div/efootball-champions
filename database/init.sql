--
-- PostgreSQL database dump
--

\restrict PvjyDAqL1c3bhbiZLsdJcVcsvkIpPTTmALJR834vg92b7FULiREyV8MOadT3QG0

-- Dumped from database version 17.12
-- Dumped by pg_dump version 17.12

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: match_reports; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.match_reports (
    id bigint NOT NULL,
    match_id bigint NOT NULL,
    reported_by bigint NOT NULL,
    home_goals integer NOT NULL,
    away_goals integer NOT NULL,
    opponent_confirmed boolean DEFAULT false NOT NULL,
    evidence_url text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT match_reports_away_goals_check CHECK ((away_goals >= 0)),
    CONSTRAINT match_reports_home_goals_check CHECK ((home_goals >= 0))
);


--
-- Name: match_reports_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.match_reports ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.match_reports_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: matchdays; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.matchdays (
    id bigint NOT NULL,
    tournament_id bigint NOT NULL,
    round_number integer NOT NULL,
    status character varying(20) DEFAULT 'pending'::character varying NOT NULL
);


--
-- Name: matchdays_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.matchdays ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.matchdays_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: matches; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.matches (
    id bigint NOT NULL,
    matchday_id bigint NOT NULL,
    home_player_id bigint NOT NULL,
    away_player_id bigint NOT NULL,
    home_goals integer,
    away_goals integer,
    status character varying(20) DEFAULT 'scheduled'::character varying NOT NULL,
    played_at timestamp with time zone,
    CONSTRAINT matches_away_goals_check CHECK (((away_goals IS NULL) OR (away_goals >= 0))),
    CONSTRAINT matches_check CHECK ((home_player_id <> away_player_id)),
    CONSTRAINT matches_home_goals_check CHECK (((home_goals IS NULL) OR (home_goals >= 0)))
);


--
-- Name: matches_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.matches ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.matches_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: players; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.players (
    id bigint NOT NULL,
    nickname character varying(50) NOT NULL,
    konami_id character varying(100),
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: players_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.players ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.players_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: tournament_players; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tournament_players (
    id bigint NOT NULL,
    tournament_id bigint NOT NULL,
    player_id bigint NOT NULL,
    registration_status character varying(20) DEFAULT 'registered'::character varying NOT NULL
);


--
-- Name: tournament_players_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.tournament_players ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.tournament_players_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: tournaments; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tournaments (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    season character varying(50),
    status character varying(20) DEFAULT 'draft'::character varying NOT NULL,
    max_players integer DEFAULT 36 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: tournaments_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.tournaments ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.tournaments_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: match_reports match_reports_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.match_reports
    ADD CONSTRAINT match_reports_pkey PRIMARY KEY (id);


--
-- Name: matchdays matchdays_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matchdays
    ADD CONSTRAINT matchdays_pkey PRIMARY KEY (id);


--
-- Name: matchdays matchdays_tournament_id_round_number_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matchdays
    ADD CONSTRAINT matchdays_tournament_id_round_number_key UNIQUE (tournament_id, round_number);


--
-- Name: matches matches_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matches
    ADD CONSTRAINT matches_pkey PRIMARY KEY (id);


--
-- Name: players players_konami_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.players
    ADD CONSTRAINT players_konami_id_key UNIQUE (konami_id);


--
-- Name: players players_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.players
    ADD CONSTRAINT players_pkey PRIMARY KEY (id);


--
-- Name: tournament_players tournament_players_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_players
    ADD CONSTRAINT tournament_players_pkey PRIMARY KEY (id);


--
-- Name: tournament_players tournament_players_tournament_id_player_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_players
    ADD CONSTRAINT tournament_players_tournament_id_player_id_key UNIQUE (tournament_id, player_id);


--
-- Name: tournaments tournaments_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournaments
    ADD CONSTRAINT tournaments_pkey PRIMARY KEY (id);


--
-- Name: match_reports match_reports_match_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.match_reports
    ADD CONSTRAINT match_reports_match_id_fkey FOREIGN KEY (match_id) REFERENCES public.matches(id);


--
-- Name: match_reports match_reports_reported_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.match_reports
    ADD CONSTRAINT match_reports_reported_by_fkey FOREIGN KEY (reported_by) REFERENCES public.players(id);


--
-- Name: matchdays matchdays_tournament_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matchdays
    ADD CONSTRAINT matchdays_tournament_id_fkey FOREIGN KEY (tournament_id) REFERENCES public.tournaments(id);


--
-- Name: matches matches_away_player_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matches
    ADD CONSTRAINT matches_away_player_id_fkey FOREIGN KEY (away_player_id) REFERENCES public.players(id);


--
-- Name: matches matches_home_player_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matches
    ADD CONSTRAINT matches_home_player_id_fkey FOREIGN KEY (home_player_id) REFERENCES public.players(id);


--
-- Name: matches matches_matchday_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matches
    ADD CONSTRAINT matches_matchday_id_fkey FOREIGN KEY (matchday_id) REFERENCES public.matchdays(id);


--
-- Name: tournament_players tournament_players_player_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_players
    ADD CONSTRAINT tournament_players_player_id_fkey FOREIGN KEY (player_id) REFERENCES public.players(id);


--
-- Name: tournament_players tournament_players_tournament_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_players
    ADD CONSTRAINT tournament_players_tournament_id_fkey FOREIGN KEY (tournament_id) REFERENCES public.tournaments(id);


--
-- PostgreSQL database dump complete
--

\unrestrict PvjyDAqL1c3bhbiZLsdJcVcsvkIpPTTmALJR834vg92b7FULiREyV8MOadT3QG0

