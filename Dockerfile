FROM cs50/server
EXPOSE 8080

# cs50/server installs requirements.txt. help50 3.0.5 uses the removed
# pkg_resources API only to look up its version. Avoid pinning old setuptools.
RUN patch "$(python3 -c 'from importlib.util import find_spec; print(find_spec("help50").origin)')" < help50.patch && \
    python3 -c 'import help50.internal'

# Run migrations once before the Passenger workers start.
CMD ["bash", "-c", "HELPERS_PATH=$(python3 docker-cmd.py) && export HELPERS_PATH && runuser -u www-data -- flask --app app db upgrade && exec passenger start"]
