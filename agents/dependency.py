
def analyze_dependencies(incidents, dependency_data):
    results = []

    dependencies = dependency_data.get("dependencies", {})

    for incident in incidents:
        failed_pipeline = incident["pipeline"]

        affected = []
        visited = set()

        def find_downstream(pipeline):
            for dependent in dependencies.get(pipeline, []):
                if dependent not in visited:
                    visited.add(dependent)
                    affected.append(dependent)
                    find_downstream(dependent)

        find_downstream(failed_pipeline)

        results.append({
            "pipeline": failed_pipeline,
            "potentially_affected_pipelines": affected,
            "impact_count": len(affected)
        })

    return results
