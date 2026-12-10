-- Formula X · Activare în Supabase SQL Editor. Instalarea nu șterge niciun cont.
BEGIN;

CREATE OR REPLACE FUNCTION private.fx_delete_student_account(expected_user uuid, confirmed boolean)
RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path = ''
AS $$
DECLARE
  student uuid := auth.uid();
  session_key uuid := (auth.jwt()->>'session_id')::uuid;
BEGIN
  IF student IS NULL OR student IS DISTINCT FROM expected_user OR NOT EXISTS (
    SELECT 1 FROM auth.sessions WHERE id = session_key AND user_id = student
  ) THEN
    RAISE EXCEPTION 'Sesiune expirată.' USING ERRCODE = '42501';
  END IF;

  -- Blocarea contului serializează ștergerea cu modificările legate de acel utilizator.
  PERFORM 1 FROM auth.users WHERE id = student FOR UPDATE;
  IF NOT FOUND OR EXISTS (SELECT 1 FROM public.staff_accounts WHERE user_id = student) THEN
    RETURN false;
  END IF;

  IF confirmed IS TRUE THEN
    -- Păstrează evidența profesorului, eliminând datele de contact și accesul elevului.
    UPDATE public.enrollments SET
      full_name = 'Elev cu cont șters', email = id::text || '@deleted.invalid',
      phone = NULL, student_message = NULL, desired_grade = NULL, teacher_note = NULL,
      status = 'inactiv', archived_at = coalesce(archived_at, now()), student_id = NULL
    WHERE student_id = student;
    DELETE FROM auth.users WHERE id = student;
    -- Cheile străine cu ON DELETE CASCADE elimină sesiunile, profilul și progresul.
  END IF;
  RETURN true;
END;
$$;

REVOKE ALL ON FUNCTION private.fx_delete_student_account(uuid,boolean) FROM PUBLIC, anon;
GRANT USAGE ON SCHEMA private TO authenticated;
GRANT EXECUTE ON FUNCTION private.fx_delete_student_account(uuid,boolean) TO authenticated;

CREATE OR REPLACE FUNCTION public.fx_delete_my_student_account(expected_user uuid, confirmed boolean)
RETURNS boolean
LANGUAGE sql SECURITY INVOKER SET search_path = ''
AS $$ SELECT private.fx_delete_student_account(expected_user, confirmed); $$;

REVOKE ALL ON FUNCTION public.fx_delete_my_student_account(uuid,boolean) FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION public.fx_delete_my_student_account(uuid,boolean) TO authenticated;
NOTIFY pgrst, 'reload schema';
COMMIT;
