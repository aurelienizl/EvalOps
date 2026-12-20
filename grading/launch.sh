# Keep the grading protocol separate from normal script input and output.
exec 3>&1 4<&0
exec >&2 </dev/null
entry=$1
shift
case "$entry" in
    *.py)
        python3 -I -B -c '
import runpy, sys
sys.argv = sys.argv[1:]
sys.path[:0] = ["/suite", "/suite/tests", "/suite/shared"]
runpy.run_path(sys.argv[0], run_name="__main__")
' "./$entry" || exit 2
        status=0
        ;;
    *.sh)
        /bin/sh "./$entry"
        status=$?
        [ "$status" -le 1 ] || exit 2
        ;;
    *) exit 2 ;;
esac
printf '{"op":"done","status":%d}\n' "$status" >&3
