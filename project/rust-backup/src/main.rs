use actix_web::{web, App, HttpRequest, HttpResponse, HttpServer};
use std::time::Instant;
use tera::{Context, Tera};

/// Calculate primes using exactly the same algorithm as Python.
fn calculate_primes_up_to(n: i32) -> Vec<i32> {
    let mut primes = Vec::new();
    let num_range = 2..=n;

    for num in num_range {
        let sqrt = (num as f64).powf(0.5) as i32;
        let mut is_prime = true;

        for i in 2..=sqrt {
            if num % i == 0 {
                is_prime = false;
                break;
            }
        }

        if is_prime {
            primes.push(num);
        }
    }

    primes
}

/// Matrix multiplication using exactly the same algorithm as Python.
#[allow(clippy::needless_range_loop)]
fn matrix_multiply(size: usize) -> Vec<Vec<i64>> {
    // Create matrix1: [[i + j for j in range(size)] for i in range(size)]
    let matrix1: Vec<Vec<i64>> = (0..size)
        .map(|i| (0..size).map(|j| (i + j) as i64).collect())
        .collect();

    // Create matrix2: [[i * j for j in range(size)] for i in range(size)]
    let matrix2: Vec<Vec<i64>> = (0..size)
        .map(|i| (0..size).map(|j| (i * j) as i64).collect())
        .collect();

    // Multiply matrices
    let mut result = Vec::new();

    for i in 0..size {
        let mut row = Vec::new();
        for j in 0..size {
            let mut sum_val: i64 = 0;
            for k in 0..size {
                sum_val += matrix1[i][k] * matrix2[k][j];
            }
            row.push(sum_val);
        }
        result.push(row);
    }

    result
}

const HTML_TEMPLATE: &str = r#"
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Performance Demo</title>
    <style>
        body { 
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        button {
            padding: 10px 20px;
            font-size: 16px;
            cursor: pointer;
        }
    </style>
</head>
<body>
    <h1>Performance Demonstration</h1>
    <form action="/" method="post">
        <button type="submit">Run Heavy Computation</button>
    </form>
    
    {% if results %}
    <h2>Results:</h2>
    <p>Time taken: {{ results.time_taken }} seconds</p>
    <h3>Statistics:</h3>
    <ul>
        <li>Number of primes found: {{ results.prime_count }}</li>
        <li>Last few primes: {{ results.last_primes }}</li>
        <li>Matrix multiplication sum: {{ results.matrix_sum }}</li>
    </ul>
    {% endif %}
</body>
</html>"#;

async fn index(req: HttpRequest) -> HttpResponse {
    let mut tera = Tera::default();
    let mut context = Context::new();

    if req.method() == actix_web::http::Method::POST {
        let start_time = Instant::now();

        // Calculate primes up to 1000000
        let primes = calculate_primes_up_to(1000000);

        // Perform 200x200 matrix multiplication
        let matrix_result = matrix_multiply(200);
        let matrix_sum: i64 = matrix_result.iter().map(|row| row.iter().sum::<i64>()).sum();

        let time_taken = start_time.elapsed().as_secs_f64();

        let last_primes = &primes[primes.len() - 5..];
        let last_primes_str = format!("{:?}", last_primes);

        context.insert("results", &serde_json::json!({
            "time_taken": format!("{:.2}", time_taken),
            "prime_count": primes.len(),
            "last_primes": last_primes_str,
            "matrix_sum": matrix_sum
        }));
    }

    match tera.render_str(HTML_TEMPLATE, &context) {
        Ok(body) => HttpResponse::Ok().content_type("text/html").body(body),
        Err(e) => {
            eprintln!("Template error: {}", e);
            HttpResponse::InternalServerError().body("Template error")
        }
    }
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    println!("Server starting at http://127.0.0.1:8080");

    HttpServer::new(|| {
        App::new()
            .route("/", web::get().to(index))
            .route("/", web::post().to(index))
    })
    .bind(("127.0.0.1", 8080))?
    .run()
    .await
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_calculate_primes_small() {
        let primes = calculate_primes_up_to(10);
        assert_eq!(primes, vec![2, 3, 5, 7]);
    }

    #[test]
    fn test_calculate_primes_larger() {
        let primes = calculate_primes_up_to(20);
        assert_eq!(primes, vec![2, 3, 5, 7, 11, 13, 17, 19]);
    }

    #[test]
    fn test_matrix_multiply_2x2() {
        let result = matrix_multiply(2);
        let expected = vec![vec![0, 1], vec![0, 2]];
        assert_eq!(result, expected);
    }

    #[test]
    fn test_matrix_multiply_3x3() {
        let result = matrix_multiply(3);
        let expected = vec![vec![0, 5, 10], vec![0, 8, 16], vec![0, 11, 22]];
        assert_eq!(result, expected);

        let total_sum: i64 = result.iter().map(|row| row.iter().sum::<i64>()).sum();
        assert_eq!(total_sum, 72);
    }
}
